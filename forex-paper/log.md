# Forex paper bot log

Paper account, $10,000 start, no real money or broker. Data: ECB daily euro reference rates (one fix a day around 16:00 CET; Yahoo and other price feeds are blocked here). Strategy and costs: see the docstring at the top of sim.py.
Price history seeded 2026-11-20 with ECB rates 2026-09-29 to 2026-11-18. Trading starts with data after 2026-11-18. Test runs 2026-11-23 to 2026-12-18.
Added 2026-11-20 at Tim's request: a separate $10,000 carry line (carry.py): long the highest-rate G10 currency vs the lowest, monthly rebalance, spread cost. Starting pick: long AUD (4.85%) / short CHF (0.00%). Rates in policy_rates.csv.

| Run date | Data through | Breakout equity | Breakout return | Carry equity | Carry return | Open positions | Closed trades | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-11-21 | 2026-11-20 | 10033.77 | +0.34% | 9890.42 | -1.10% | GBPUSD short 1.31513 | 0 | manual run; added 2026-11-19, 2026-11-20; new GBPUSD short at 1.31513 (2026-11-19); carry rebalance 2026-11-19: AUD/CHF |
| 2026-11-23 | 2026-11-23 | 10101.45 | +1.01% | 9827.87 | -1.72% | GBPUSD short 1.31513; EURUSD short 1.0939 | 0 | added 2026-11-23; new EURUSD short at 1.0939 (2026-11-23) |
| 2026-11-24 | 2026-11-24 | 10036.19 | +0.36% | 9840.85 | -1.59% | GBPUSD short 1.31513; EURUSD short 1.0939 | 0 | added 2026-11-24 |
| 2026-11-25 | 2026-11-25 | 10125.27 | +1.25% | 9657.00 | -3.43% | GBPUSD short 1.31513; EURUSD short 1.0939 | 0 | added 2026-11-25 |
| 2026-11-26 | 2026-11-26 | 10012.33 | +0.12% | 9791.74 | -2.08% | GBPUSD short 1.31513; EURUSD short 1.0939 | 0 | added 2026-11-26 |
| 2026-11-27 | 2026-11-27 | 10012.53 | +0.13% | 9862.30 | -1.38% | GBPUSD short 1.31513; EURUSD short 1.0939 | 0 | added 2026-11-27 |
| 2026-11-30 | 2026-11-30 | 10196.03 | +1.96% | 9833.21 | -1.67% | GBPUSD short 1.31513; EURUSD short 1.0939 | 0 | added 2026-11-30 |
| 2026-12-02 | 2026-12-01 | 10168.72 | +1.69% | 9923.25 | -0.77% | GBPUSD short 1.31513; EURUSD short 1.0939 | 0 | added 2026-12-01 |
| 2026-12-03 | 2026-12-02 | 10284.64 | +2.85% | 9967.28 | -0.33% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.35777 | 0 | added 2026-12-02; new USDJPY long at 161.35777 (2026-12-02) |
| 2026-12-04 | 2026-12-03 | 10251.51 | +2.52% | 9943.65 | -0.56% | GBPUSD short 1.31513; EURUSD short 1.0939 | 1 | added 2026-12-03; exit USDJPY long (stop) P&L -123.98 |
| 2026-12-07 | 2026-12-07 | 10195.61 | +1.96% | 9954.51 | -0.45% | GBPUSD short 1.31513; EURUSD short 1.0939 | 1 | added 2026-12-04, 2026-12-07; 50-day buy USDJPY at 161.0499 (2026-12-04) |
| 2026-12-08 | 2026-12-08 | 10214.13 | +2.14% | 9972.63 | -0.27% | GBPUSD short 1.31513; EURUSD short 1.0939 | 1 | added 2026-12-08 |
| 2026-12-09 | 2026-12-09 | 10092.43 | +0.92% | 9989.32 | -0.11% | GBPUSD short 1.31513; EURUSD short 1.0939 | 1 | added 2026-12-09 |
| 2026-12-10 | 2026-12-10 | 10172.36 | +1.72% | 10025.95 | +0.26% | GBPUSD short 1.31513; EURUSD short 1.0939 | 1 | added 2026-12-10 |
| 2026-12-11 | 2026-12-11 | 10294.22 | +2.94% | 9952.97 | -0.47% | GBPUSD short 1.31513; EURUSD short 1.0939 | 1 | added 2026-12-11 |
| 2026-12-15 | 2026-12-14 | 10494.74 | +4.95% | 9953.36 | -0.47% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-14; new USDJPY long at 161.86535 (2026-12-14) |
| 2026-12-16 | 2026-12-15 | 10606.90 | +6.07% | 9924.05 | -0.76% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-15 |
| 2026-12-16 | 2026-12-16 | 10730.61 | +7.31% | 9893.88 | -1.06% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-16 |
| 2026-12-17 | 2026-12-16 | 10730.61 | +7.31% | 9893.88 | -1.06% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | no new data |
| 2026-12-18 | 2026-12-17 | 10610.54 | +6.11% | 9924.33 | -0.76% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-17 |
| 2026-12-21 | 2026-12-21 | 10649.19 | +6.49% | 9971.26 | -0.29% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-18, 2026-12-21 |
| 2026-12-22 | 2026-12-21 | 10649.19 | +6.49% | 9971.26 | -0.29% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | no new data |
| 2026-12-23 | 2026-12-22 | 10678.59 | +6.79% | 9975.97 | -0.24% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-22 |
| 2026-12-24 | 2026-12-23 | 10735.38 | +7.35% | 9992.20 | -0.08% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-23 |
| 2026-12-25 | 2026-12-24 | 10716.26 | +7.16% | 10008.75 | +0.09% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-24 |
| 2026-12-28 | 2026-12-28 | 10800.84 | +8.01% | 9993.78 | -0.06% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-28 |
| 2026-12-29 | 2026-12-28 | 10800.84 | +8.01% | 9993.78 | -0.06% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | no new data |
| 2026-12-30 | 2026-12-29 | 10843.96 | +8.44% | 10024.32 | +0.24% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-29 |
| 2026-12-31 | 2026-12-30 | 11013.99 | +10.14% | 10000.09 | +0.00% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-30 |
| 2027-01-01 | 2026-12-31 | 11026.95 | +10.27% | 10024.83 | +0.25% | GBPUSD short 1.31513; EURUSD short 1.0939; USDJPY long 161.86535 | 1 | added 2026-12-31 |

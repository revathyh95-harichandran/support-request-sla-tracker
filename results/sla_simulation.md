# SLA breach simulation: no reminders vs 75 % reminder

Simulated, synthetic data. 500 requests, 200 runs, forget=0.2, react=0.8. Reproduce with `python data/simulate_sla.py`. Assumptions are in the script docstring.

| scenario | breach rate (mean) | 90 % range over runs |
|---|---|---|
| no reminder | 32.5% | 29.4% – 35.4% |
| reminder | 22.6% | 19.8% – 25.2% |

| priority | no reminder | reminder |
|---|---|---|
| High | 32.1% | 22.4% |
| Medium | 32.5% | 22.7% |
| Low | 32.7% | 22.4% |

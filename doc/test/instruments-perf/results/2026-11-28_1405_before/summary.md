CPU in % of ONE core, whole process, mean over the phase (p95 of 1 s samples).

| Instrument | Build | Idle | Busy | Max | PSS | Xruns |
|---|---|---|---|---|---|---|
| essaim | `essaim-linux-91cbfd5` | 4.3 % (p95 5) | 15.1 % (p95 16) | 17.0 % (p95 18) | 6.0 → 7.5 MB | 0 |
| phasma | `phasma-linux-7584fda` | 6.3 % (p95 7) | 10.4 % (p95 12) | 14.0 % (p95 16) | 26.0 → 46.9 MB | 0 |
| res | `res-linux-ec5ac98` | 15.6 % (p95 16) | 22.2 % (p95 23) | 22.8 % (p95 24) | 8.6 → 8.8 MB | 0 |

Busy phase, top threads (scheduling class: TS = normal, RTnn = SCHED_FIFO priority nn):

| Instrument | Threads | Panel WS traffic | PipeWire node quanta |
|---|---|---|---|
| essaim | TS 14.2 % · TS 0.8 % · main TS 0.3 % | 41.8 kB/s | [300] |
| phasma | TS 8.5 % · TS 1.0 % · TS 0.6 % | 37.8 kB/s | [256] |
| res | TS 20.2 % · TS 1.0 % · main TS 0.8 % | 57.8 kB/s | [256] |

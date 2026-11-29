CPU in % of ONE core, whole process, mean over the phase (p95 of 1 s samples).

| Instrument | Build | Idle | Busy | Max | PSS | Xruns |
|---|---|---|---|---|---|---|
| essaim | `essaim-linux-217d2d6` | 2.8 % (p95 4) | 11.9 % (p95 13) | 13.5 % (p95 14) | 7.8 → 9.3 MB | 0 |
| phasma | `phasma-linux-6a8cbc9` | 3.0 % (p95 4) | 7.8 % (p95 9) | 11.9 % (p95 13) | 19.5 → 25.1 MB | 0 |
| res | `res-linux-0135c7b` | 8.7 % (p95 10) | 15.3 % (p95 16) | 15.4 % (p95 16) | 10.1 → 10.3 MB | 0 |

Busy phase, top threads (scheduling class: TS = normal, RTnn = SCHED_FIFO priority nn):

| Instrument | Threads | Panel WS traffic | PipeWire node quanta |
|---|---|---|---|
| essaim | RT70 11.6 % · main TS 0.2 % · TS 0.2 % | 41.9 kB/s | [300, 0] |
| phasma | RT70 6.5 % · TS 0.6 % · TS 0.3 % | 37.8 kB/s | [256, 0] |
| res | RT70 14.6 % · main TS 0.5 % · TS 0.2 % | 57.9 kB/s | [256, 0] |

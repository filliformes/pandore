CPU in % of ONE core (all cores saturated), whole process, mean over the phase (p95 of 1 s samples).

| Instrument | Build | Idle | Busy | Max | PSS | Xruns |
|---|---|---|---|---|---|---|
| res | `res-linux-ec5ac98` | – | 22.0 % (p95 23) | – | 8.6 → 8.6 MB | 0 |

Busy phase, top threads (scheduling class: TS = normal, RTnn = SCHED_FIFO priority nn):

| Instrument | Threads | Panel WS traffic | PipeWire node quanta |
|---|---|---|---|
| res | TS 20.4 % · TS 0.8 % · main TS 0.8 % | 57.0 kB/s | [256] |

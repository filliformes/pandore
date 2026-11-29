#!/usr/bin/env python3
"""Markdown tables from bench.py results.  usage: summarize.py RESULTS_DIR"""
import glob, json, os, sys

rows, threads = [], []
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    if f.endswith("system.json"):
        continue
    r = json.load(open(f))
    pid = str(r["pid"])
    build = os.path.basename(r["dir"].rstrip("/"))
    cells, pss, xr = [], [], 0
    for ph in ("idle", "busy", "max"):
        s = r["phases"].get(ph)
        if not s:
            cells.append("–"); continue
        p = s[pid]
        cells.append(f"{p['cpu_pct_one_core']:.1f} % (p95 {p['cpu_p95']:.0f})")
        pss.append(p["mem_kB_end"]["Pss"] / 1024)
        xr += s["pw_xruns"]
        if ph == "busy":
            top = list(p["threads"].items())[:3]
            label = lambda k: ("main " if k.split("/")[1] == pid else "") + k.split("/")[2]
            threads.append(f"| {r['name']} | " + " · ".join(f"{label(k)} {v:.1f} %" for k, v in top) +
                           f" | {s['ws_kB_per_s']} kB/s | {s['pw_quanta']} |")
    rows.append(f"| {r['name']} | `{build}` | " + " | ".join(cells) +
                f" | {min(pss):.1f} → {max(pss):.1f} MB | {xr} |")

stress = " (all cores saturated)" if any(json.load(open(f)).get("stress") for f in
                                          glob.glob(os.path.join(sys.argv[1], "*.json"))
                                          if not f.endswith("system.json")) else ""
print(f"CPU in % of ONE core{stress}, whole process, mean over the phase (p95 of 1 s samples).\n")
print("| Instrument | Build | Idle | Busy | Max | PSS | Xruns |")
print("|---|---|---|---|---|---|---|")
print("\n".join(rows))
print("\nBusy phase, top threads (scheduling class: TS = normal, RTnn = SCHED_FIFO priority nn):\n")
print("| Instrument | Threads | Panel WS traffic | PipeWire node quanta |")
print("|---|---|---|---|")
print("\n".join(threads))

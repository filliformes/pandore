#!/usr/bin/env python3
"""Sample CPU (per process + per thread), memory (RSS/PSS/USS/swap) and ctx switches.

usage: sample.py SECONDS PID [PID...]   -> JSON on stdout
"""
import json, os, sys, time

HZ = os.sysconf("SC_CLK_TCK")
PAGE = os.sysconf("SC_PAGE_SIZE")


def stat(path):
    with open(path) as f:
        s = f.read()
    comm = s[s.index("(") + 1 : s.rindex(")")]
    rest = s[s.rindex(")") + 2 :].split()
    return comm, int(rest[11]) + int(rest[12]), ("RT%s" % rest[37]) if rest[38] in ("1","2") else "TS"  # utime+stime, sched


def threads(pid):
    out = {}
    for t in os.listdir(f"/proc/{pid}/task"):
        try:
            comm, ticks, pol = stat(f"/proc/{pid}/task/{t}/stat")
            out[t] = (f"{comm}/{t}/{pol}", ticks)
        except (FileNotFoundError, ProcessLookupError):
            pass
    return out


def mem(pid):
    m = {}
    with open(f"/proc/{pid}/smaps_rollup") as f:
        for line in f:
            p = line.split()
            if p[0] in ("Rss:", "Pss:", "Private_Clean:", "Private_Dirty:", "Swap:", "SwapPss:"):
                m[p[0][:-1]] = int(p[1])
    with open(f"/proc/{pid}/status") as f:
        for line in f:
            if line.startswith(("VmHWM", "VmRSS", "Threads", "voluntary_ctxt", "nonvoluntary_ctxt")):
                k, v = line.split(":")
                m[k] = int(v.split()[0])
    m["USS"] = m.get("Private_Clean", 0) + m.get("Private_Dirty", 0)
    return m


def sysstat():
    with open("/proc/stat") as f:
        p = f.readline().split()[1:]
    v = list(map(int, p))
    idle = v[3] + v[4]
    return sum(v), idle


def main():
    secs = float(sys.argv[1])
    pids = [int(x) for x in sys.argv[2:]]
    t0 = time.monotonic()
    th0 = {p: threads(p) for p in pids}
    pr0 = {p: stat(f"/proc/{p}/stat")[1] for p in pids}
    m0 = {p: mem(p) for p in pids}
    s0 = sysstat()
    peak = {p: dict(m0[p]) for p in pids}
    cpu_series = {p: [] for p in pids}
    last = dict(pr0)
    lt = t0
    while time.monotonic() - t0 < secs:
        time.sleep(1.0)
        now = time.monotonic()
        for p in pids:
            try:
                tk = stat(f"/proc/{p}/stat")[1]
                cpu_series[p].append(100.0 * (tk - last[p]) / HZ / (now - lt))
                last[p] = tk
                mm = mem(p)
                for k in ("Rss", "Pss", "USS", "Swap"):
                    peak[p][k] = max(peak[p].get(k, 0), mm.get(k, 0))
            except FileNotFoundError:
                pass
        lt = now
    dt = time.monotonic() - t0
    s1 = sysstat()
    res = {"seconds": round(dt, 1),
           "system_cpu_pct_of_all_cores": round(100.0 * (1 - (s1[1] - s0[1]) / max(1, s1[0] - s0[0])), 1)}
    for p in pids:
        try:
            th1 = threads(p)
            m1 = mem(p)
            tot = stat(f"/proc/{p}/stat")
        except FileNotFoundError:
            res[str(p)] = "exited"
            continue
        per = {}
        for tid, (comm, ticks) in th1.items():
            d = ticks - th0[p].get(tid, (comm, 0))[1]
            key = comm
            per[key] = per.get(key, 0) + d
        per = {k: round(100.0 * v / HZ / dt, 2) for k, v in sorted(per.items(), key=lambda kv: -kv[1]) if v > 0}
        s = sorted(cpu_series[p])
        res[str(p)] = {
            "comm": tot[0],
            "cpu_pct_one_core": round(100.0 * (tot[1] - pr0[p]) / HZ / dt, 2),
            "cpu_p95": round(s[int(0.95 * (len(s) - 1))], 1) if s else None,
            "cpu_max_1s": round(s[-1], 1) if s else None,
            "threads": per,
            "mem_kB_end": {k: m1.get(k) for k in ("Rss", "Pss", "USS", "Swap", "VmHWM", "Threads")},
            "mem_kB_peak": {k: peak[p].get(k) for k in ("Rss", "Pss", "USS", "Swap")},
            "ctxsw_per_s": {
                "vol": round((m1["voluntary_ctxt_switches"] - m0[p]["voluntary_ctxt_switches"]) / dt),
                "invol": round((m1["nonvoluntary_ctxt_switches"] - m0[p]["nonvoluntary_ctxt_switches"]) / dt),
            },
        }
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

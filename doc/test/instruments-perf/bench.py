#!/usr/bin/env python3
"""Run one instrument from a scratch copy, drive its panel over WebSocket, sample each phase.

usage: bench.py NAME DIR BINARY PORT OUT.json
  env PULSE_SINK / PULSE_SOURCE are passed to the instrument (run_all.sh sets them).
  env QUICK=1   only the busy phase, 30 s
  env STRESS=1  saturate every core with busy loops during each measured phase

Phases (settle, then measure): idle = boot state, untouched, one panel client connected;
busy = a playing scene; max = every macro at the top. Each phase reports the instrument's CPU
(whole process and per thread, with scheduling class), PSS/RSS/USS, context switches,
PipeWire xruns on its nodes, the WebSocket traffic one panel receives, and PipeWire's own CPU.
"""
import asyncio, json, os, signal, subprocess, sys, time
import websockets

HERE = os.path.dirname(os.path.abspath(__file__))
name, d, binary, port, outp = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
PW = [int(p) for p in subprocess.run(["pgrep", "-x", "pipewire|pipewire-pulse"],
                                     capture_output=True, text=True).stdout.split()]

# the shared panel controls (gui/common): {c: id, v: value}
IDLE = {}
BUSY = {"leftpad.x": 0.8, "leftpad.y": 0.5, "rightpad.x": 0.6, "rightpad.y": 0.6,
        "k1": 0.5, "k2": 0.6, "k3": 0.6, "k4": 0.5, "slider": 0.5}
MAX = {"leftpad.x": 1.0, "leftpad.y": 1.0, "rightpad.x": 1.0, "rightpad.y": 1.0,
       "k1": 0.9, "k2": 1.0, "k3": 1.0, "k4": 1.0, "slider": 1.0}
PHASES = [("idle", IDLE, 8, 40), ("busy", BUSY, 10, 50), ("max", MAX, 10, 40)]
if os.environ.get("QUICK"):
    PHASES = [("busy", BUSY, 15, 30)]


def pw_err(node):
    """ERR column summed over this app's PipeWire nodes, and their quanta (second pw-top frame)."""
    out = subprocess.run(["pw-top", "-b", "-n", "2"], capture_output=True, text=True).stdout.splitlines()
    rows = [l.split() for l in out if l.rstrip().endswith(node)]
    rows = rows[len(rows) // 2:]
    tot, quants = 0, []
    for r in rows:
        try:
            tot += int(r[8]); quants.append(int(r[2]))
        except (ValueError, IndexError):
            pass
    return tot, quants


def stressors(n):
    return [subprocess.Popen(["sh", "-c", "while :; do :; done"], start_new_session=True) for _ in range(n)]


async def main():
    log = open(os.path.join(d, f"{name}.bench.log"), "w")
    args = [f"./{binary}"] + (["--port", str(port)] if binary != "res_web" else [])
    proc = subprocess.Popen(args, cwd=d, stdout=log, stderr=subprocess.STDOUT,
                            stdin=subprocess.DEVNULL, start_new_session=True)
    t0 = time.monotonic()
    for _ in range(80):
        if subprocess.run(f"ss -ltn | grep -q ':{port} '", shell=True).returncode == 0:
            break
        await asyncio.sleep(0.25)
    else:
        proc.kill(); sys.exit(f"{name} did not start, see {d}/{name}.bench.log")

    stats = {"bytes": 0, "msgs": 0, "last": None}
    results = {"name": name, "dir": d, "pid": proc.pid, "startup_s": round(time.monotonic() - t0, 2),
               "stress": bool(os.environ.get("STRESS")), "phases": {}}
    async with websockets.connect(f"ws://127.0.0.1:{port}/ws", max_size=None) as ws:
        async def reader():
            async for m in ws:
                stats["bytes"] += len(m); stats["msgs"] += 1
                try:
                    if json.loads(m).get("type") == "state":
                        stats["last"] = m
                except (ValueError, AttributeError):
                    pass
        rt = asyncio.create_task(reader())
        for ph, ctl, settle, dur in PHASES:
            for c, v in ctl.items():
                await ws.send(json.dumps({"c": c, "v": v}))
            await asyncio.sleep(settle)
            e0, _ = pw_err(binary)
            b0, m0 = stats["bytes"], stats["msgs"]
            st = stressors(os.cpu_count()) if os.environ.get("STRESS") else []
            sp = await asyncio.create_subprocess_exec(sys.executable, os.path.join(HERE, "sample.py"), str(dur),
                                                      str(proc.pid), *map(str, PW), stdout=subprocess.PIPE)
            out, _ = await sp.communicate()
            for p in st:
                os.killpg(p.pid, signal.SIGTERM)
            e1, quanta = pw_err(binary)
            s = json.loads(out)
            s["pw_xruns"] = e1 - e0
            s["pw_quanta"] = quanta
            s["ws_kB_per_s"] = round((stats["bytes"] - b0) / 1024 / dur, 1)
            s["ws_msgs_per_s"] = round((stats["msgs"] - m0) / dur, 1)
            try:
                tel = json.loads(stats["last"]).get("telem", {})
                s["telem"] = {k: tel.get(k) for k in ("in", "out", "voices", "mod_awake") if k in tel}
                s["pool"] = json.loads(stats["last"]).get("pool")
            except Exception:
                pass
            results["phases"][ph] = s
            p = s[str(proc.pid)]
            print(f"[{name}] {ph}: cpu={p['cpu_pct_one_core']}% pss={p['mem_kB_end']['Pss']/1024:.1f}MB "
                  f"xruns={s['pw_xruns']} out={s.get('telem', {}).get('out')}", flush=True)
        rt.cancel()
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=6)
    except subprocess.TimeoutExpired:
        proc.kill()
    with open(outp, "w") as f:
        json.dump(results, f, indent=1)


asyncio.run(main())

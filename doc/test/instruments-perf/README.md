# Instrument performance on the Pandore

How much of the Pandore the instruments actually use, measured on the box itself with the real
instruments (Essaim, Phasma, Res) running on the Pandore audio card. This is the reference test:
rerun it after any change to an instrument, the stack or the OS, and compare with the results
kept in [`results/`](results/).

**Short answer (2026-11-28, N100, 8 GB):** the heaviest instrument (Res) used about a quarter of
one of the four cores, and no instrument used more than 50 MB of RAM. CPU and memory are not
the limit on either Pandore (8 or 16 GB). An efficiency pass then cut the CPU by 21–31 % in a busy
scene and 35–52 % at rest, measured again on the box (2026-11-29), with the sound unchanged; Res now
uses 15 % of one core. See [Results](#results).

## The box

| | |
|---|---|
| Compute | LattePanda Mu, Intel N100: 4 E-cores, no SMT, AVX2, 0.7–3.4 GHz |
| RAM | 8 GB (the 16 GB Pandore has the same N100) |
| OS | CachyOS, kernel 7.3, `powersave` governor with EPP `performance` (intel_pstate defaults) |
| Audio | PipeWire 48 kHz, the Pandore USB card (`alsa_output.usb-Hephaestus_Labs_Pandore…`) |
| Instruments | miniaudio duplex @ 48 kHz through PipeWire's Pulse layer, web panel over WebSocket, OLED frames to `pandore-daemon` |

## Method

`run_all.sh` does everything below and undoes its audio setup when it exits.

1. **The real builds, untouched.** For each instrument it takes the newest
   `~/instruments/builds/<name>-linux-<commit>/` (what `pandore-launch` runs) and runs a scratch
   copy of it, so the build's `config/` and `state/` are never written.
2. **One instrument at a time,** as on stage. Any running instrument is stopped first.
3. **Same input for all three.** A 20 s test signal (kicks, snares, hats, a saw chord pad, a sine
   sweep and a formant buzz, `gen_signal.py`) loops into a virtual source (`audit_feed`), which
   becomes the instrument's input. The room mic would be silent or different on each run, and
   these instruments do little without input (Phasma's onset pool, Essaim's granulator and Res's
   looper all feed on it).
4. **The real output.** The instrument plays to the Pandore card, so PipeWire's timing is the
   deployed one. The card is muted during the run (`MUTE=0` to listen) and restored after.
5. **Driven like a player would.** A WebSocket client connects to the panel (so the instrument
   pays its GUI broadcast cost) and sends the shared panel controls (`{c: id, v: value}`):

   | Phase | Settle | Measure | Controls |
   |---|---|---|---|
   | idle | 8 s | 40 s | none: boot state, untouched |
   | busy | 10 s | 50 s | pads 0.5–0.8, K1–K4 0.5–0.6, slider 0.5 |
   | max | 10 s | 40 s | every macro at the top (K1 0.9) |

6. **What is measured,** once per second from `/proc` (`sample.py`), plus `pw-top`:
   - CPU of the whole process and of each thread, in % of **one** core (100 % = one core full);
     mean and p95 of the 1 s samples. The thread's scheduling class is recorded (TS = normal,
     RTnn = SCHED_FIFO priority nn).
   - Memory: PSS (the fair share of RAM, the number to add up), RSS, USS, swap, at the end and peak.
   - Xruns: the ERR counter of the instrument's PipeWire nodes, before and after the phase.
   - The WebSocket traffic one panel receives, and PipeWire's own CPU (`pipewire`, `pipewire-pulse`).
   - The instrument's own telemetry (in/out level, voices, pool) to prove it was really playing.
7. **Stress variant** (`STRESS=1`): every core saturated by busy loops during each measured phase,
   to see whether the audio holds when something else eats the CPU (a browser, a build).

### Run it

```bash
cd doc/test/instruments-perf
./run_all.sh                 # the three instruments, ~10 min, results/<date>_<time>/
QUICK=1 ./run_all.sh         # busy phase only, 30 s each
STRESS=1 QUICK=1 ./run_all.sh res
python3 summarize.py results/<run>   # the tables below, from the JSON
```

Needs `python-websockets` and `python-numpy`. Stop anything heavy first (another test session,
a build): the test reads per-process CPU, so other load doesn't change an instrument's number
much, but it adds noise and it can change the xrun count. `system.json` records what else was
playing on PipeWire during the run.

### Limits of the method

- 1 s samples give the average load, not the worst callback. A spike that lasts one block
  (e.g. an analysis that runs every 2048 samples) is invisible here; the xrun count is what
  catches it if it matters.
- Xruns are PipeWire's count on the instrument's stream nodes. With the Pulse layer the client
  has a deeper buffer than a JACK client, so this test is lenient about latency.
- The browser showing the panel isn't measured. Each open panel pulls 40–60 kB/s of state and
  OLED frames; a browser tab costs more CPU and RAM than the instrument (hundreds of MB).
- The busy and max scenes are the same control values for the three instruments: comparable
  between runs, not a musical performance.

## Results

### Before the efficiency pass: 2026-11-28 14:05

Builds `essaim-linux-91cbfd5`, `phasma-linux-7584fda`, `res-linux-ec5ac98` (branch `dataflou-9.3`).
Raw data: [`results/2026-11-28_1405_before/`](results/2026-11-28_1405_before/).

| Instrument | Idle | Busy | Max | PSS | Xruns |
|---|---|---|---|---|---|
| Essaim | 4.3 % | 15.1 % | 17.0 % | 6.0 → 7.5 MB | 0 |
| Phasma | 6.3 % | 10.4 % | 14.0 % | 26.0 → 46.9 MB | 0 |
| Res | **15.6 %** | **22.2 %** | **22.8 %** | 8.6 → 8.8 MB | 0 |

CPU in % of one core (the N100 has four). A second busy pass matched within 0.3 points.

- **The audio thread is the instrument:** 80–93 % of the CPU (Essaim 14.2 of 15.1 %, Phasma 8.5 of
  10.4 %, Res 20.2 of 22.2 %). The network thread (audio streaming to the ensemble peers) costs about
  1 %, the panel and WebSocket thread under 1 %.
- **Res costs 15.6 % doing nothing:** every stage of its chain computed at mix 0.
- **Phasma's memory grows while it plays** (its onset pool fills): 26 → 47 MB in 3 minutes. The
  pool has a ceiling, so it plateaus well under 100 MB.
- **Under full load the audio held:** Res busy with all four cores saturated → 0 xruns, its own
  CPU unchanged (22.0 %). The audio threads ran SCHED_OTHER (normal priority); the kernel favours
  a thread that sleeps most of each period, and the Pulse layer buffers generously.
- PipeWire itself: 1.5–1.8 % (`pipewire`) + 0.9–1.4 % (`pipewire-pulse`) of one core.

### After the efficiency pass: 2026-11-29 01:15

Builds `essaim-linux-217d2d6`, `phasma-linux-6a8cbc9`, `res-linux-0135c7b` (branch `dataflou-9.3`,
built by `bringup/install.sh --only apps`). Same `run_all.sh`, signal and scenes as the before run;
Spatif was closed for the run, so nothing else took the instruments' outputs.
Raw data: [`results/2026-11-29_0115_after/`](results/2026-11-29_0115_after/).

| Instrument | Idle | Busy | Max | PSS | Xruns |
|---|---|---|---|---|---|
| Essaim | 4.3 → **2.8 %** | 15.1 → **11.9 %** | 17.0 → **13.5 %** | 7.8 → 9.3 MB | 0 |
| Phasma | 6.3 → **3.0 %** | 10.4 → **7.8 %** | 14.0 → **11.9 %** | 19.5 → 25.1 MB | 0 |
| Res | 15.6 → **8.7 %** | 22.2 → **15.3 %** | 22.8 → **15.4 %** | 10.1 → 10.3 MB | 0 |

Before → after, whole process, in % of one core.

- **Busy scene: −21 % (Essaim), −25 % (Phasma), −31 % (Res).** At rest: −35 %, −52 %, −44 %. Res
  is still the heaviest, at 15 % of one core instead of 22 %.
- **The audio threads now run realtime** (`RT70` = SCHED_FIFO 70 in the threads table, all three).
  Audio thread in the busy scene: Essaim 14.2 → 11.6 %, Phasma 8.5 → 6.5 %, Res 20.2 → 14.6 %.
- **The network thread went from about 1 % to 0.2 %.** The two ensemble peers were absent in both
  runs (`peers alive=0/2` in the logs). Before the pass the instruments still streamed audio to them.
- **Phasma's memory:** 47 MB → 25 MB at the end of the three phases (one buffer per onset, shared by its roles).
- Essaim's and Res's PSS rose by about 1.5 MB, but their RSS did not change (13.4 and 15.3 MB):
  fewer other processes shared their library pages during this run. They do not use more memory.
- Panel traffic (one WebSocket client): Essaim 42 kB/s, Phasma 38 kB/s, Res 58 kB/s, as before.

#### The same changes, offline

Offline means each instrument's own engine rendering a fixed input (noise, clicks, tones) through
its real process function, with FTZ/DAZ as in the callback, no audio device: the audio thread's work
alone, in % of one core in real time (best of 3). It is not the same number as the live test
(which counts the whole process with the panel connected and the network thread). This is how each
change was measured and its sound checked before it went on the box.

| Instrument | Scenario | Before | After |
|---|---|---|---|
| Essaim | untouched | 2.39 % | 1.73 % |
| | busy | 10.38 % | 8.76 % |
| | max | 16.02 % | 13.72 % |
| Phasma | untouched | 2.91 % | 0.85 % |
| | busy | 6.00 % | 4.96 % |
| | max | 11.03 % | 10.26 % |
| Res | untouched | 11.62 % | 6.53 % |
| | busy | 23.58 % | 18.00 % |
| | max | 26.93 % | 22.15 % |

Res's **worst block** went from 2.8 ms to 1.2 ms. The period is 2.67 ms, so before the pass its
pitch detector alone could overrun a period every 2048 samples. It is now spread over the next hop,
and its results are identical (published up to 896 samples later).

**The sound did not change.** Every change was checked by rendering the engine before and after on
the same input: bit-identical, or below −100 dBFS (libm calls replaced by rotators or polynomial sines).
The two documented exceptions are a filter that restarts from rest when its stage comes back from 0:
Essaim's granulator DC blocker (−31 dBFS, gone in 2 s) and Res's wavefolder (−46 dBFS for 100 ms).
Rules that came out of it, for anyone touching these instruments:

- **No `-ffast-math`**: the NaN self-heal guards rely on it being off.
- **No FMA contraction** (`-ffp-contract=off` under `PANDORE_X86_64_V3`): last-bit changes are
  amplified by Essaim's resonant filters (−37 dBFS), Res's always-recording loop (−33 dBFS) and
  Phasma's sequencer decisions (+2.6 dBFS). With contraction off, `-march=x86-64-v3` is
  bit-identical and brings nothing measurable, so the option stays off by default.
- **A reverb that keeps taking input at mix 0 is not bypassed**: raising the mix brings back the last
  seconds (or a frozen hold). A stage is only bypassed when its state is exactly zero, or when coming
  back cannot be heard.

What changed, in short (details in each instrument's CLAUDE.md and commits):

- **All three**: the audio thread asks for realtime (SCHED_FIFO 70, under PipeWire's 88; falls back
  to a normal thread if refused); `-fno-math-errno`; the network thread no longer sends audio to
  peers the coordination bus does not hear, and waits on its socket (10 ms) instead of waking every
  1 ms when nobody listens.
- **Res**: DSP back at `-O3` (it was forced to `-O2`); the pitch detector vectorised and spread;
  input and output FX constants computed per block; the tremolo, the lofi and the wavefolder skipped
  at zero; one loop scan per pass for the screen and the panel; no `free()` on the audio thread.
- **Essaim**: the swarm computes only the oscillator shapes a timbre blends; reverb LFOs as rotators;
  the granulator runs silently at Room 0; telemetry and screen on the monotonic clock.
- **Phasma**: filter coefficients recomputed only when their settings move (through a mailbox that
  also removes a data race); Super Boum, the FX space and the spectral bank vectorised and asleep when
  silent; segment copies skipped when a voice already holds it; one buffer per onset shared by its
  roles (pool memory 21.2 → 5.3 MB in a synthetic test).

Checks: all offline ctests pass (Essaim 8, Phasma 19, Res 6; the multicast `mesh_verify` not run
on the box), zero new warnings.

## What fills the 8 GB

At the time of the test, with Essaim running: 3.4 GB used, 4.2 GB available, 1.2 GB of swap in
use. The instruments are 6–50 MB each. What used the RAM was the desktop and the tools open on
it: Claude Desktop 1.3 GB, Claude Code sessions 1 GB, plasmashell 0.23 GB, kwin 0.12 GB. On a
show machine, closing those frees more than any instrument uses, and an instrument does not
need the 16 GB Pandore. Moving one there only helps if that box has a faster CPU.

## Reading a new run

- **Compare the busy column** between runs of the same builds: it is the most stable (±0.5).
- **Budget:** one N100 core at 100 % is the hard limit for an instrument's audio thread (it is
  single-threaded). Below 50 % there is margin for the worst callback; the instruments are at
  8–15 % in a busy scene (2026-11-29).
- **The audio thread should show `RT70`.** `TS` means the realtime request was refused (rtprio
  limit, or a build without the efficiency pass); it still works, with less protection from other load.
- **Any xrun is a finding.** Rerun the phase; if it repeats, look at what else ran (`system.json`)
  and at the instrument's log in the results folder.
- **PSS that keeps climbing in the idle phase** (no input change) is a leak; climbing in busy/max
  can be a pool filling (Phasma) — check it plateaus with a longer run.

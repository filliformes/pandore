---
name: pandore-audio
description: The audio work on the Pandore (LattePanda Mu, N100, CachyOS, PipeWire) with Vincent's instruments (Phasma, Essaim, Res) and Spatif, the ensemble's spatialization server. Use it whenever a task touches the Pandore's sound, testing audio on a Pandore, building or launching the instruments or Spatif there, their routing in PipeWire / JACK, Spatif's panel and features (binaural monitor / HRTF, trajectories, motions, scenes, transport, MIDI, modes), the audio test bench (banc), the Pandore bringup installer and desktop icons, the dataflou 9.3 mesh, or measurements (latency, xruns, CPU cost, the instruments' performance test and efficiency) — even when the request only names one of them ("teste l'audio", "lance Essaim", "Spatif ne prend pas Phasma", "Spatif n'ouvre pas", "pourquoi rien ne sort").
---

# Audio on the Pandore: the instruments and Spatif

Vincent (GitHub **filliformes**, formerly fillioning; speaks **French**: answer in French, plainly) builds a family of
standalone C99 audio programs for the **Pandore**, an instrument-prototyping box: LattePanda Mu (Intel N100, 4
E-cores), CachyOS, PipeWire, a Teensy USB audio bridge to the board's codec. Report what you **measured**, never what
should happen; say what was not checked (especially: "not heard yet").

## Rules (always)

- **Silence unless Vincent says yes, at that moment.** Speakers or headphones may be on. Anything that makes sound
  (a loop test, ▶, a tone, starting an instrument, opening a program on a real output, raising a volume) needs his
  yes for that action. Silent checks (build, tests, a device writing zeros, a second Spatif on no audio) are fine.
- **His instruments are his**: do not stop, kill or restart Phasma, Essaim or Res yourself (it cuts his sound; the
  auto-mode classifier refuses it too). Explain and suggest `! pkill -x phasma`. The one exception is the
  performance test (`run_all.sh`, below), which stops the running instrument: run it only after he says the box is
  free, and restart what was running afterwards.
- **Restarting Spatif** gives the programs back (they play straight to the outputs a moment) and resets every source
  (places, modulations, trajectories are not kept across runs; scenes are). Say so; while he is using it, let him
  restart it (⏻ then the icon).
- **No system changes without his yes**: no package install, no PipeWire / governor / group / limit change, no
  `sudo`. Suggest `! <command>` for him to run (e.g. `! sudo paccache -rk1`). Downloads into a repo's `vendor/`
  (gitignored, checked by sha256 in `vendor/fetch.sh`) are how dependencies and data come in.
- **Commit and push only when he asks.** Spatif: branch `claude/gifted-hawking-00wka9`, never `main`, identity
  `filliformes <vfillion.av@gmail.com>` set in the repo. The pandore repo (`bringup/`): commits go to `main` (as he
  approved), identity `flou` set in that repo. End messages with the Co-Authored-By line.
- Other Claude sessions may run on this Pandore (an audit feeding Phasma through a virtual sink `audit_feed`, the
  bringup scripts). Look before touching what you did not create.
- **Never `pkill -f` / `pgrep -f` a pattern that your own command line contains** (it matches your shell: killing it
  ends your command). Find a process by `pgrep -x <name>` and check `ps -o args= -p <pid>`.
- The disk is a 55 GB eMMC and fills up (88 % on 2026-11-29): `df -h /` before big downloads.

## Where things are

| What | Where |
|---|---|
| Instruments' sources | `~/instruments/src/{Phasma,essaim,res}` (each has a CLAUDE.md and docs/design-spec.md) |
| Instruments' builds (newest wins) | `~/instruments/builds/<name>-linux-<commit>/`. A new build folder starts with the repo's `config/`: panel settings saved in the old folder are not carried over |
| What the Pandore runs | branch **`dataflou-9.3`** of each instrument, worktrees `~/instruments/wt/{essaim,Phasma,res}` (what `install.sh --only apps` builds); the clones in `src/` stay on `main` |
| Instruments' performance test | `~/source_control/pandore/doc/test/instruments-perf/` (`run_all.sh`, method, results before / after the efficiency pass) |
| Spatif | `~/instruments/spatif` (its CLAUDE.md; `docs/design-spec.md` §13 = the build log with every measurement) |
| Spatif's settings (gitignored) | `config/audio.toml` (mode, driver, devices, monitor + head, exclusions, outputs), `transport.toml` (tempo, speed, MIDI), `scenes.json`, `dataflou.toml` |
| Pandore hardware/software repo | `~/source_control/pandore` (`bringup/`: installer, `pandore-launch`, icons, this skill; `doc/test/bringup/`, `doc/errata/`) |
| dataflou 9.3 | `~/source_control/124_dataflou` (`124_dataflou_cpp`: C/C++ API, `release-9.3.0/`: dataflou-node, dataflou-link) |
| Launcher + icons | `~/instruments/bin/pandore-launch`, `~/instruments/icons/`, `~/Desktop/*.desktop` |
| Palinopsia (visual sibling: its look and its UI habits are the family's) | `~/Applications/Palinopsia-*.AppImage` (extract with `--appimage-extract`, its UI is in `resources/app.asar`); source on GitHub `filliformes/palinopsia` |

Ports: Phasma **7070**, Essaim **7075**, Res **7777**, Spatif **7790**, banc **7791**, Pandore daemon **8080**.
This skill is also in `~/source_control/pandore/bringup/skills/pandore-audio/` (installed by `install.sh --only
skill`): after changing one copy, copy it to the other.

## Launching

- Desktop icons run `~/instruments/bin/pandore-launch phasma|essaim|res|banc|spatif|daemon`.
  **One instrument at a time** (the daemon sees them as one client: starting one stops the others). **Spatif and the
  banc run beside them** and stop nothing.
- Spatif's launcher: `~/instruments/spatif/tools/spatif-launch.sh` (starts `spatif_web` if nothing listens on 7790,
  opens the panel); `... install` puts its icon on the desktop.
- Spatif can start the instruments itself (INSTRUMENTS row; `tools/spatif-instrument.sh start|stop|list`): one at a
  time in the Pandore mode (it stops the others), several in the normal mode.
- **"Spatif n'ouvre pas"**: `ss -ltnp | grep 7790`. If another process holds the port (seen: Phasma, started by an
  older Spatif that let it inherit its socket — fixed: children get no descriptors, sockets are close-on-exec), the
  icon believes Spatif runs. That process must stop (his yes) before Spatif can start.
- New Pandore: `~/source_control/pandore/bringup/install.sh` (steps deps, stack, apps, banc, audio, desktop, skill;
  `--only desktop` etc.). Its `banc` step builds `spatif_web` and `banc` at `PANDORE_SPATIF_REF` (default the Spatif
  branch above, `main` once merged).

## The audio chain and its traps (measured)

- The Teensy bridge shows as **"Pandore"** (USB high speed, 2 in / 2 out, **48 kHz**; a 44.1 kHz firmware breaks
  everything), and as a MIDI device "Pandore MIDI 1". The Mu exposes it on `USB2_P6` (BIOS-limited).
- **PipeWire's default output may be the screen's HDMI**, not the Pandore. Pick devices by name ("Pandore").
- **PipeWire's sink volume applies to JACK clients too.** At 40 % (−24 dB) a test tone is nearly inaudible and a
  loop click falls under a −30 dBFS detector. Check `pactl get-sink-volume`, raise it only with his yes, restore it.
- **Under JACK, PipeWire's port order changes between openings.** Spatif's aio ties channels to the physical ports
  in a fixed order: the preferred device first (the Pandore in the Pandore mode: outputs 1-2 = its headphone / line
  out), USB, the rest, **HDMI last**, each named after its port. Check with `pw-link -l` before making sound.
- **Switching Spatif's driver (Pulse <-> JACK) renumbers its outputs**: under Pulse the one device's 2 outputs; under
  JACK every physical port plus 16 free ports (`spatif:free_out_N`, "libre N", connected to nothing). Check the
  headphone monitor and the speakers' outputs after a switch; a speaker mapped onto the headphone pair is mixed into
  the binaural. Binaural-only listening: monitor on 1-2, speakers on the free outputs. **Programs are taken only
  under JACK.**
- Under JACK, aio opens **one client**: a miniaudio playback device at the server's rate plus input ports of its own
  (`capture0..`, `app_in_N`) read in each JACK cycle. **Never miniaudio's duplex under JACK**: it calls back in
  1024-frame chunks off JACK's cycles; our own ports read empty there.
- A PipeWire JACK client does not choose the graph's quantum (seen 256 while Spatif asked 128); `PIPEWIRE_LATENCY`
  does.
- **Rev A0 line outputs J12 have tip and sleeve swapped** (draft erratum ERR-005, branch
  `doc/pandore16-audio-bringup` of the pandore repo): a fully inserted TS plug shorts SIG+ to SIG− (near silence).
  Use the headphone out **J7**, headers **EXP5/EXP6**, or a cross-wired adapter. A J12 loop that does not come back
  says nothing about the software.
- The **48 kHz stopgap firmware** runs the Teensy and crystal X5 apart (bitcrushed sound): latency figures taken
  with it are not the repaired board's. The round trips of 2026-11-28 (40.5 / 48.9 / 63.1 ms at blocks 64 / 128 /
  256, ~30 ms unexplained) went through the old duplex ring: **to measure again** (a loop test makes sound).
- N100 cost (thread CPU time, one core): analysis 61–62 % for 128 sources, panner every block 33–34 %, matrix
  2 % (128 sources x 8 routes), measured-HRIR monitor 5 % with 8 speakers playing and 26 % with all 128, structural
  binaural 15–16 %; 30 min of JACK at block 128: 0 xrun.

## The instruments: what they cost, and rules for their DSP (measured)

- **Cost on the N100** (`run_all.sh`, 2026-11-29, builds essaim 217d2d6, Phasma 6a8cbc9, res 0135c7b; whole process,
  % of one core, idle / busy / max): **Res 8.7 / 15.3 / 15.4**, Essaim 2.8 / 11.9 / 13.5, Phasma 3.0 / 7.8 / 11.9;
  0 xruns; memory 9–25 MB (PSS). Before the efficiency pass of 2026-11-28: Res 15.6 / 22.2 / 22.8, Essaim
  4.3 / 15.1 / 17.0, Phasma 6.3 / 10.4 / 14.0 (and Phasma 47 MB). The audio thread is 84–97 % of it; network thread
  0.2 %, panel thread under 1 %; one open panel pulls 38–58 kB/s.
- **Neither CPU nor RAM is the limit.** The 16 GB Pandore has the same N100: moving an instrument there gains nothing.
  The 8 GB fills with the desktop and the tools on it (Claude Desktop 1.3 GB, Claude Code 1 GB), not the instruments.
- **The audio threads run realtime**: `ps -L -o cls,rtprio,comm -p <pid>` shows `FF 70` (the test's table: `RT70`).
  miniaudio context with `ma_thread_priority_realtime` and `MA_PTHREAD_REALTIME_THREAD_PRIORITY 70` (its default 99
  is above the user's rtprio limit 98 and would be refused). `TS` = refused or an older build; it still plays: with
  SCHED_OTHER and all four cores saturated, Res held 0 xruns (the Pulse layer buffers deeply).
- The instruments open a miniaudio duplex through PipeWire's Pulse layer; `PULSE_SINK` / `PULSE_SOURCE` choose the
  devices (`pandore-launch` sets the Pandore card).
- **Rules for any change to their DSP** (details in each instrument's CLAUDE.md):
  - render the engine offline before and after on the same input: **bit-identical, or below −100 dBFS**;
  - **no `-ffast-math`** (the NaN self-heal guards need it off);
  - **no FMA contraction**: it moved Essaim's resonant filters by −37 dBFS, Res's always-recording loop by −33 dBFS
    and Phasma's sequencer decisions. `PANDORE_X86_64_V3` (off by default) adds `-march=x86-64-v3
    -ffp-contract=off`, and with contraction off it brings nothing measurable;
  - miniaudio already sets FTZ/DAZ in its callback: don't add it;
  - **a reverb still fed at mix 0 is not bypassed**: raising the mix brings back its last seconds or a frozen hold.
    A stage is skipped only when its state is exactly zero, or when its return cannot be heard.
- The network thread (audionet) sends audio only to peers the coordination bus hears (`[coord] peers alive=N/2` in
  the log). With none, it waits 10 ms on its socket instead of waking 1000 times a second.
- Phasma passes its settings to the audio thread through a seqlock mailbox (`setbox.h`): one writer (the Control
  thread), and the audio thread never waits. Res spreads its pitch detector over the hop (worst block 1.2 ms for a
  2.67 ms period) and frees nothing on the audio thread.

## Testing without sound

- `cd ~/instruments/spatif && bash tests/pandore/run.sh` — build, the test suites (8: pan, ana, matrix, drift,
  binaural, hrir, delivery, utf8), ASan+UBSan, cost, host, devices (silent), report in `build-pandore/report.md`.
  `LONG=1` adds 30 min of stability. `run.sh ports` shows which PipeWire port each JACK channel reaches.
  `LOOP=o,i DRIVER=jack BLOCK=128 bash tests/pandore/run.sh loop` measures the round trip — **sound**, his yes only.
- **A second Spatif to try things** while his runs: `build-pandore/rel/spatif_web --gui gui --port 7795 --config
  <scratch dir> --no-dataflou` with `driver = "none"` in that dir's `audio.toml` (no device, no programs taken; the
  null clock still runs the engine, so meters and the binaural monitor can be measured). Not in the Pandore mode if
  you start instruments (it stops the others); fake instruments with `PANDORE_INSTRUMENTS=<dir>` holding
  `builds/res-linux-x/res_web` = a script that sleeps. Stop it by its pid, never `pkill -f`.
- Driving a panel without a browser: Python `websockets` against `ws://127.0.0.1:<port>/ws` (JSON; the protocol is in
  `src/spatif_web.c`'s header; send `{"t":"hello"}` to get `info`, `tempo`, `midi`, `scenes`).
- Headless screenshots: `firefox --headless --no-remote --profile <tmp> --screenshot` shoots at `load`, before the
  WebSocket data: load the panel in an iframe beside an image served 4–6 s late (a tiny Python server), and a copy of
  `gui/` with a line appended to `app.js` to select a source or click a control.
- A JACK input checked in silence: a tiny libjack client writing a sine, linked ONLY to the port under test
  (amplitude 0 until it has checked its links), and the receiving program's meters. JACK clients are not autoconnected.
- `build-pandore/rel/aio_probe [driver device sr block secs]` opens a device in silence and counts.
- **The instruments' performance test**: `cd ~/source_control/pandore/doc/test/instruments-perf && ./run_all.sh`
  (~10 min; `QUICK=1`, `STRESS=1`, or name one instrument). It runs the newest builds from scratch copies, one at a
  time, on the real Pandore card **muted** (`MUTE=0` makes sound: his yes only), fed the same test signal through a
  virtual source `audit_feed`. It drives the panel over WebSocket, samples `/proc` and `pw-top`, and puts the audio
  setup back when it exits. Before running it:
  - it **stops the running instrument**, and doesn't restart it: you need his yes that the box is free;
  - **close Spatif** (`kill -INT <pid>`, his yes). Otherwise Spatif takes each instrument and also plays it to the
    HDMI (`spatif:playback2/3`), which the mute does not cover.

  Compare with `results/2026-11-29_0115_after/`. Before committing results, cut the JSON `dir` field down to the
  build name. Afterwards, restart what was running (`spatif-launch.sh`, then `pandore-launch <name>`).
- **banc** (`tools/banc`, :7791): the audio test bench GUI (channel map, a signal on one output, input meters, loop
  latency, stability, Markdown reports). Opens nothing at start; ■ SILENCE / Esc.

## Spatif: what it does now

**Panel** (`gui/`, French, Palinopsia's "studio" theme: orange accent, cyan = modulated; every control answers
hover / press / focus, what was applied glows briefly). Tabs ESPACE / SALLE / AUDIO / MONITEUR / RÉSEAU (`#salle`,
`#audio`... open one). ⏻ quits cleanly (or `pkill -INT -x spatif_web`). The stage resizes against the inspector and
the plan against the dome (handles; double-click = default). Panel changes need only a reload; engine / host changes
need a restart.

**Sources.** No test sources: chosen physical inputs and **programs that play**. Under JACK each program playing to
a physical output becomes a source named after it; Spatif **takes** it (its direct links removed) and gives it back
when the source is removed (× / Suppr), the audio reopens or Spatif quits; every second it retakes a program that came
back on the outputs (Firefox re-creates its stream). A crash leaves programs unlinked: relink with `pw-link`.
Exclusions in AUDIO → PROGRAMMES QUI JOUENT. A removed program comes back with "↺ ramener" (under the cards), where
it was. **Mode** (AUDIO tab): Pandore (its card first, one instrument at a time, a program arrives in front) or
normal (several instruments, each arriving at its own place with its own preset).

**Moving them.** Drag on the plan (direction, distance), wheel over a source (height), PLACE sliders, and:
- **spatialisation auto** (presets): à la MapSPAT, respiration, errance, quantique, rythmique, rebonds, ressort,
  chaos, gravité, nuée;
- **the matrix** (M per parameter, drag a descriptor or a free source onto a parameter or a MOUVEMENTS chip, the
  GRILLE): the sound's descriptors, LFOs, random, walk, onsets, the beat (global tempo), quantum jumps, tunnel,
  orbital → place, spreads, rotation, sends, jump, scatter, superposition, entanglement, and the motions bounce,
  spring, Lorenz chaos, Kepler gravity, flock (boids, give it to several sources);
- **trajectories** as SpatGRIS / ControlGris names them (circle, ellipse, spirals, square, triangle, each cw / ccw;
  drawn on the plan with ✎; elevation up-down), duration in seconds or beats, there and back, cycles, deviation,
  dampening;
- **dice** everywhere (Palinopsia's 🎲 / ↺, ↶ undoes the last draw): each parameter, each section, the M, the
  modulation bar, the GRILLE, the trajectory, every source at once;
- **scenes** (bottom bar): a source's spatialization or all of them with the tempo, recalled by a click or a learnt
  MIDI note, even with no panel open.

**Time and MIDI.** Bottom bar: freeze, TAP (tap tempo), BPM, speed: the whole spatialization's time = tempo / 120 x
speed. MIDI through the ALSA sequencer (client "Spatif", every hardware source incl. "Pandore MIDI 1"; Linux only):
tap, freeze, tempo, speed, master learnt in the bar's MIDI menu; scenes learn notes.

**Headphone monitor** (AUDIO → ÉCOUTE CASQUE): measured HRIRs (SOFA through libmysofa, installed on the Pandore with
MIT KEMAR; the Neumann KU100 of TH Köln, CC BY 3.0, in `vendor/hrtf/` via `vendor/fetch.sh`, is the default), each
speaker a virtual loudspeaker at its real distance (delay, 1/r, air, near field), a virtual room for the
direct-to-reverberant ratio, elevation emphasis; or the light structural model (Windows, no libmysofa). Loudness
matched between the two. +2.7 ms latency.

**dataflou 9.3**: node "Spatif" through `libdataflou.a` 9.3.0 (Linux x86_64 / macOS; Windows builds without).
Catalog `master`, `sources/1..16/{name,on,az,el,dist,spread_h,spread_v,level,sub,now/*,ana/*}`; what it shows is
chosen in the RÉSEAU tab (Palinopsia's DataflouPublish logic), kept in `config/dataflou.toml`. A node on the C++ core
sees only **128 entries of a tree, 32 per group**. C API: `df_watch()` every param whose mesh sets you want; a probe
node needs `df_monitor(n, true)`. The Pandore already runs dataflou nodes "scene" and "pandore".

**Build**: `bash vendor/fetch.sh` once (miniaudio, ASIO SDK, dataflou-cpp, the KU100), then
`cmake -S . -B build-pandore/rel -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build-pandore/rel`.
libmysofa and alsa-lib are used where their headers are found (CMake checks). Spatif's own code must stay
warning-free (gcc and MSVC /W3) and build on Windows (no VLAs, no unguarded POSIX).

## Before you finish

Write what you measured in Spatif's `docs/design-spec.md` §13 (or the instrument's own log; after a change to an
instrument's DSP, rerun `run_all.sh` and add the results to `doc/test/instruments-perf/`), keep its CLAUDE.md
current, update this skill (both copies) when a trap or a feature changes, show Vincent, and commit only when he
says so.

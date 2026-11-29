---
name: pandore-audio
description: The audio work on the Pandore (LattePanda Mu, N100, CachyOS, PipeWire) with Vincent's instruments (Phasma, Essaim, Res) and Spatif, the ensemble's spatialization server. Use it whenever a task touches the Pandore's sound, testing audio on a Pandore, building or launching the instruments or Spatif there, their routing in PipeWire / JACK, the audio test bench (banc), the Pandore bringup installer and desktop icons, the dataflou 9.3 mesh, or measurements (latency, xruns, CPU cost) — even when the request only names one of them ("teste l'audio", "lance Essaim", "Spatif ne prend pas Phasma", "pourquoi rien ne sort").
---

# Audio on the Pandore: the instruments and Spatif

Vincent (GitHub **filliformes**, formerly fillioning; speaks **French**: answer in French) builds a family of
standalone C99 audio programs for the **Pandore**, an instrument-prototyping box: LattePanda Mu (Intel N100, 4
E-cores), CachyOS, PipeWire, a Teensy USB audio bridge to the board's codec. Report what you **measured**, never what
should happen; ask before assuming.

## Rules (always)

- **Silence unless Vincent says yes, at that moment.** Speakers may be on. Anything that makes sound (a loop test,
  ▶, a tone, opening a program on a real output, raising a volume) needs his explicit yes for that action. Silent
  checks (build, tests, opening a device that writes zeros) are fine.
- **No system changes without his yes**: no package install, no PipeWire / governor / group / limit change, no
  `sudo`. Suggest `! <command>` for him to run (e.g. `! sudo paccache -rk1`).
- **Commit and push only when he asks; never on `main`.** Spatif works on branch `claude/gifted-hawking-00wka9`.
  Git identity on this Pandore is set per repo (`git config user.name filliformes`, `user.email
  vfillion.av@gmail.com`), not globally.
- Other Claude sessions may run on the same Pandore at the same time (an audit feeding Phasma through a virtual sink
  `audit_feed`, the bringup scripts). Look before touching what you did not create; never `pkill -f` a pattern that
  also matches your own shell's command line (it kills the shell).
- The disk is a 55 GB eMMC and fills up: check `df -h /` before big downloads.

## Where things are

| What | Where |
|---|---|
| Instruments' sources | `~/instruments/src/{Phasma,essaim,res}` (each has a CLAUDE.md and docs/design-spec.md) |
| Instruments' builds (newest wins) | `~/instruments/builds/<name>-linux-<commit>/` |
| Spatif | `~/instruments/spatif` (its CLAUDE.md, `docs/design-spec.md` §13 = the build log with every measurement) |
| Pandore hardware/software repo | `~/source_control/pandore` (`bringup/`: installer, `pandore-launch`, icons; `doc/test/bringup/`, `doc/errata/`) |
| dataflou 9.3 | `~/source_control/124_dataflou` (`124_dataflou_cpp`: C/C++ API, `release-9.3.0/`: dataflou-node, dataflou-link) |
| Launcher + icons | `~/instruments/bin/pandore-launch`, `~/instruments/icons/`, `~/Desktop/*.desktop` |
| Palinopsia (visual sibling, its look is the family's) | `~/Applications/Palinopsia-*.AppImage`; source on GitHub `filliformes/palinopsia` |

Ports: Phasma **7070**, Essaim **7075**, Res **7777**, Spatif **7790**, banc **7791**, Pandore daemon **8080**.

## Launching

- Desktop icons run `~/instruments/bin/pandore-launch phasma|essaim|res|banc|spatif|daemon`.
  **One instrument at a time** (the daemon sees them as one client: starting one stops the others). **Spatif and the
  banc run beside them** and stop nothing.
- Spatif's own launcher: `~/instruments/spatif/tools/spatif-launch.sh` (starts `spatif_web` if not running, opens
  :7790); `... install` puts its icon on the desktop.
- New Pandore: `~/source_control/pandore/bringup/install.sh` (steps deps, stack, apps, banc, audio, desktop;
  `--only desktop` etc.). Its `banc` step builds `spatif_web` and `banc` at `PANDORE_SPATIF_REF` (default the Spatif
  branch above, `main` once merged). 

## The audio chain and its traps (measured)

- The Teensy bridge shows as **"Pandore"** (USB high speed, 2 in / 2 out, **48 kHz**; a 44.1 kHz firmware breaks
  everything). The Mu exposes it on `USB2_P6` (BIOS-limited).
- **PipeWire's default output may be the screen's HDMI**, not the Pandore. Pick devices by name ("Pandore").
- **PipeWire's sink volume applies to JACK clients too.** At 40 % (−24 dB) a test tone is nearly inaudible and a
  loop click falls under a −30 dBFS detector. Check `pactl get-sink-volume`, raise it only with his yes, restore it.
- **Under JACK, PipeWire's port order changes between openings** (once HDMI first, later Pandore first): a speaker
  test once went to the HDMI. Spatif's aio now ties channels to the physical ports in a **fixed order: the Pandore first**
  (outputs 1-2 = its headphone / line out), other USB, the rest, **HDMI last**, and names each channel after its port
  ("Pandore Analog Stereo FL"). Always check with `pw-link -l` before making sound.
- **Switching Spatif's driver (Pulse <-> JACK) renumbers its outputs**: under Pulse it has the one device's 2 outputs,
  under JACK every physical port plus 16 free ports (`spatif:free_out_N`, "libre N", outputs 5..20, connected to
  nothing). Check the headphone monitor (AUDIO tab, ÉCOUTE CASQUE) and the speakers' outputs after a switch; a speaker
  mapped onto the headphone pair is mixed into the binaural. For binaural-only listening: monitor on 1-2, speakers on
  the free outputs (`[outputs]` in config/audio.toml, or "décaler de 4").
- Under JACK, aio opens **one client**: a miniaudio playback device at the server's rate plus input ports of its own
  (`capture0..`, `app_in_N`) read in each JACK cycle. **Never miniaudio's duplex under JACK**: it calls back in 1024-frame
  chunks off JACK's cycles; ports read with `jack_port_get_buffer` there come back empty (the program inputs carried no
  sound until 2026-11-28) and the input lags by its ring.
- Silent check of a JACK input: a tiny libjack client writing a sine, linked ONLY to the port under test (amplitude 0
  until it has checked its links), and the receiving program's meters. JACK clients are not autoconnected.
- **Rev A0 line outputs J12 have tip and sleeve swapped** (draft erratum ERR-005, branch
  `doc/pandore16-audio-bringup` of the pandore repo): a fully inserted TS plug shorts SIG+ to SIG− (near silence),
  half inserted it passes. Use the headphone out **J7**, headers **EXP5/EXP6**, or a cross-wired adapter. A J12 loop
  that does not come back says nothing about the software.
- The **48 kHz stopgap firmware** runs the Teensy and crystal X5 apart (bitcrushed sound, a steady tone): latency
  figures taken with it are not the repaired board's.
- Measured 2026-11-28 (two clocks under JACK, stopgap firmware, out 2 → in 2): round trip 40.5 / 48.9 / 63.1 ms at
  blocks 64 / 128 / 256 (drivers announce 6.7 / 13.3 / 26.7; the bridge is said to be 5–10 ms). ~30 ms unexplained;
  taken through miniaudio's duplex ring (since removed): to measure again.
- A PipeWire JACK client does not choose the graph's quantum (seen: 256 while Spatif asked 128); `PIPEWIRE_LATENCY`
  does.
- N100 cost, 128 sources / speakers (thread CPU time, one core): analysis 61–62 %, binaural 15–16 %, panner every
  block 33–34 %, matrix 1.7 %; 30 min of JACK at block 128: 0 xrun.

## Tools

- `cd ~/instruments/spatif && bash tests/pandore/run.sh` — build, 7 test suites, ASan+UBSan, cost, host, devices
  (silent), report in `build-pandore/report.md`. `LONG=1` adds 30 min of stability. `run.sh ports` (silent) shows
  which PipeWire port each JACK channel reaches. `LOOP=o,i DRIVER=jack BLOCK=128 bash tests/pandore/run.sh loop`
  measures the round trip — **sound**, only with his yes; `AIO_PROBE_LOOP_DB=-50` for a weak return.
- `build-pandore/rel/aio_probe [driver device sr block secs]` — open a device in silence and count; `AIO_PROBE_IN=`
  for a separate input device.
- **banc** (`tools/banc`, :7791): the audio test bench GUI — channel map with port names and PipeWire volumes,
  signal on one output and a tour of the outputs, input meters, live or swept loop latency, stability over a chosen
  time, Markdown reports in `build-pandore/banc-rapports/`. Opens nothing at start; ■ SILENCE / Esc.
- Driving a web panel without a browser: Python `websockets` against `ws://127.0.0.1:<port>/ws` (JSON, protocol in
  each host's header). Headless screenshots: `firefox --headless --no-remote --profile <tmp> --screenshot` — it
  shoots at `load`, before WebSocket data; to see data, load the panel in an iframe beside an image served 3 s late.

## Spatif (what it does now)

- `src/spatif_web.c` host + `gui/` panel (French, Palinopsia's "studio" theme: orange accent, cyan = modulated).
  Tabs ESPACE / SALLE / AUDIO / MONITEUR / RÉSEAU; `#salle`, `#audio`, `#moniteur`, `#reseau` open one. ⏻ quits
  cleanly (or `pkill -INT spatif_web`).
- **No test sources**: only chosen physical inputs and **programs that play**. Under JACK it opens 16 inputs
  (`spatif:app_in_N`), and each program **playing to a physical output** (Essaim, Phasma, Res…) becomes a source
  named after it; Spatif **takes** it (removes its direct links to the outputs) and gives it back (links restored)
  when the source is removed (× / Suppr), the audio reopens or Spatif quits. Every second it takes a taken program
  again if it came back on the outputs (Firefox re-creates its stream at each new sound). A crash leaves it unlinked: relink with
  `pw-link`. Exclusions: AUDIO tab, PROGRAMMES QUI JOUENT (`exclude_programs` in `config/audio.toml`).
- A removed source: a program comes back with "↺ ramener" (under the cards) or "reprendre" (AUDIO tab), where it
  was; a physical input by ticking it again.
- Quantum-inspired randomness in the matrix: sources "sauts quantiques", "effet tunnel", "orbitale"; destinations
  "superposition" (width until measured by an event, then one place, Born weights; Zeno) and "intrication" (follows
  another source at an angle); preset "quantique".
- Bottom bar: freeze, TAP (tap tempo), BPM, speed: the whole spatialization's time = tempo / 120 x speed. MIDI via
  the ALSA sequencer (client "Spatif", every hardware source incl. "Pandore MIDI 1"), learnt in the bar's MIDI menu;
  config/transport.toml.
- Mode (AUDIO tab): "Pandore" (Pandore card first, one instrument at a time) or "normal" (several instruments started
  from the INSTRUMENTS row, each with its own place and preset). Presets also "quantique" and "rythmique".
- Trajectories (SpatGRIS's): circle / ellipse / spirals / square / triangle cw-ccw, drawn on the plan, elevation
  up-down; duration in s or beats. Dice 🎲 / ↺ / ↶ on every parameter and section.
- Motions (MOUVEMENTS chips, presets): rebonds, ressort, chaos (Lorenz), gravité (Kepler), nuée (boids, give it to
  several sources).
- Headphone monitor: measured HRIRs (SOFA via libmysofa, installed on the Pandore with MIT KEMAR; KU100 TH Köln in
  vendor/hrtf by vendor/fetch.sh), speakers' real distances + a virtual room (DRR) + elevation emphasis; AUDIO tab
  ÉCOUTE CASQUE (tête, distance, pièce, élévation). Scenes (bottom bar): per source or global, recalled by MIDI note.
- Moving: drag on the plan (direction, distance), wheel over a source (height), PLACE sliders. Automatic
  spatialization: "spatialisation auto" (à la MapSPAT: pitch → elevation, loudness → distance, brightness → width,
  noisiness → rotation speed, onsets → jumps; respiration; errance); M per parameter, drag a descriptor onto a
  parameter, the GRILLE.
- **dataflou 9.3**: node "Spatif" through `libdataflou.a` 9.3.0 (Linux x86_64 / macOS; Windows builds without).
  Catalog: `master`, `sources/1..16/{name,on,az,el,dist,spread_h,spread_v,level,sub,now/*,ana/*}`. What it **shows**
  is chosen in the RÉSEAU tab (Palinopsia's DataflouPublish logic: `g:<group>` / `p:<path>`), kept in
  `config/dataflou.toml`. A node on the C++ core sees only **128 entries of a tree, 32 per group** — keep under it.
  C API: call `df_watch()` on every param whose mesh sets you want; a probe node needs `df_monitor(n, true)` to see
  others' values. The Pandore already runs dataflou nodes "scene" and "pandore".
- Build: `bash vendor/fetch.sh` once (miniaudio, ASIO SDK, dataflou-cpp), then
  `cmake -S . -B build-pandore/rel -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build-pandore/rel`.
  Spatif's own code must stay warning-free (gcc and MSVC /W3) and build on Windows (no VLAs, no unguarded POSIX).

## Before you finish

Write what you measured in Spatif's `docs/design-spec.md` §13 (or the instrument's own log), show Vincent, and commit
only when he says so.

# Pandore software bringup

Puts a new Pandore in service with its instruments (Phasma, Essaim, Res), Spatif and its audio
test bench (`banc`), and the desktop icons that launch them. The hardware bring-up guide is in
[`doc/test/bringup/`](../doc/test/bringup/); this folder is the software that comes after it.

## Before

- CachyOS/Arch installed, logged in as the user who will play the box (not root).
- This machine's SSH key on `gitlab.artificiel.org` (the Pandore stack, `677_pandore`).
- `gh auth login` done (the instruments and Spatif are private GitHub repos).
- The board powered and plugged in, so the Pandore audio card shows up in PipeWire.

## Install

```bash
git clone https://github.com/filliformes/pandore.git ~/source_control/pandore
~/source_control/pandore/bringup/install.sh
```

Each step skips what is already done, so run it again after a pull. Spatif is cloned at
`PANDORE_SPATIF_REF` (its working branch until it is merged into `main`). `--help` lists the options:
`--only deps,stack,apps,banc,audio,desktop,skill`, `--stack` to rebuild the stack, `--rebuild` for the apps.

| Step | What it does |
|---|---|
| `deps` | git, base-devel, cmake, ninja, github-cli, libnotify, libpulse |
| `stack` | packages `677_pandore` at `ecran-instrument` (instruments can take the screen; `main` once merged), installs them, then `sudo pandore-setup` on a first install or `sudo pandore-flash` on an upgrade. Refuses to flash when the running kernel has no modules (a kernel update without a reboot): the RP2350 BOOTSEL drive needs `usb_storage` |
| `apps` | Phasma, Essaim, Res at `dataflou-9.3`, built from worktrees in `~/instruments/wt/` and packaged in `~/instruments/builds/<name>-linux-<commit>/` |
| `banc` | Spatif (`spatif_web`) and its test bench (`banc`) in `~/instruments/spatif/build-pandore/rel/`, with miniaudio and dataflou 9.3 fetched by Spatif's `vendor/fetch.sh` |
| `audio` | "Pandore Input 1" (left) and "Pandore Input 2" (right) as mono inputs, from `pipewire/60-pandore-inputs.conf.in` |
| `desktop` | `~/instruments/bin/pandore-launch`, the icons, launchers on the desktop and in the menu |
| `skill` | the Claude Code skill `/pandore-audio` (`skills/pandore-audio/SKILL.md`) into `~/.claude/skills/`: the audio work on the Pandore with the instruments and Spatif (rules, where things are, launching, the traps measured, the tools) |

## The icons

Phasma, Essaim, Res: stop the instrument that is running and start this one on the Pandore card,
then open its panel. **One instrument at a time**: the daemon sees every instrument on the box as
the same client, so two would steal the encoder, the IMU and the screen from each other.
Pandore daemon: its diagnostic page (`:8080`). Banc d'essai: the test bench (`:7791`).
Spatif: the spatialization server (`:7790`), started if it is not running. It runs **beside** the
instruments, stops none of them, and takes what they play (under JACK).

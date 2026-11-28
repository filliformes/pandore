#!/usr/bin/env bash
# bringup/install.sh — put a Pandore in service with its instruments, its audio test bench and
# the desktop icons that launch them. Safe to run again: each step skips what is already done.
#
#   bringup/install.sh                 every step (the stack only if it is not installed yet)
#   bringup/install.sh --only apps,desktop
#   bringup/install.sh --stack         rebuild and reinstall the Pandore stack too
#   bringup/install.sh --rebuild       rebuild the apps even when that commit is already built
#
# Steps, in order:
#   deps     build tools from pacman (git, base-devel, cmake, ninja, github-cli, libnotify)
#   stack    the Pandore daemon + MCU firmware, packaged from 677_pandore (GitLab, SSH key needed),
#            then `sudo pandore-setup` on a first install, or `sudo pandore-flash` on an upgrade
#   apps     Phasma, Essaim and Res (GitHub, private: `gh auth login` first), built and packaged
#            into ~/instruments/builds/<name>-linux-<commit>/
#   banc     Spatif (spatif_web) and its audio test bench (banc), built into ~/instruments/spatif/build-pandore/rel/
#   audio    "Pandore Input 1" (left) and "Pandore Input 2" (right) as mono PipeWire sources
#   desktop  ~/instruments/bin/pandore-launch, the icons, and launchers on the desktop and in the menu
#   skill    the Claude Code skill /pandore-audio (skills/pandore-audio) into ~/.claude/skills/
#
# Environment overrides: PANDORE_STACK_REF (default ecran-instrument), PANDORE_APPS_REF (default
# dataflou-9.3), PANDORE_SPATIF_REF (default claude/gifted-hawking-00wka9), PANDORE_STACK_DIR (default
# ~/source_control/677_pandore), PANDORE_INSTRUMENTS (default ~/instruments).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTR="${PANDORE_INSTRUMENTS:-$HOME/instruments}"
BUILDS="$INSTR/builds"
STACK_REF="${PANDORE_STACK_REF:-ecran-instrument}"   # the screen takeover; main once it is merged
APPS_REF="${PANDORE_APPS_REF:-dataflou-9.3}"          # the instruments' native Pandore support
SPATIF_REF="${PANDORE_SPATIF_REF:-claude/gifted-hawking-00wka9}"   # the bench, the launcher, dataflou; main once merged
STACK_REPO="ssh://git@gitlab.artificiel.org:30001/projets/677_pandore.git"
STACK_DIR="${PANDORE_STACK_DIR:-$HOME/source_control/677_pandore}"
GH_OWNER=filliformes
ALL_STEPS="deps stack apps banc audio desktop skill"

c_ok='\033[0;32m'; c_step='\033[1;33m'; c_warn='\033[0;31m'; c_off='\033[0m'
step() { echo -e "\n${c_step}>>> $*${c_off}"; }
ok()   { echo -e "${c_ok}  ✓ $*${c_off}"; }
warn() { echo -e "${c_warn}  ! $*${c_off}"; }
die()  { warn "$*"; exit 1; }

ONLY="" FORCE_STACK=0 NO_STACK=0 REBUILD=0
while [ $# -gt 0 ]; do
    case "$1" in
        --only)     ONLY="${2:?--only needs a list, e.g. apps,desktop}"; shift ;;
        --only=*)   ONLY="${1#--only=}" ;;
        --stack)    FORCE_STACK=1 ;;
        --no-stack) NO_STACK=1 ;;
        --rebuild)  REBUILD=1 ;;
        -h|--help)  sed -n '2,/^set -euo/p' "$0" | grep '^#' | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) die "unknown argument: $1 (see --help)" ;;
    esac
    shift
done
wanted() { [ -z "$ONLY" ] || [[ ",$ONLY," == *",$1,"* ]]; }

[ "$(id -u)" -ne 0 ] || die "run as your user, not root (makepkg refuses root; sudo is asked for when needed)"
command -v pacman >/dev/null || die "pacman not found: this is for the Pandore's Arch / CachyOS"

# The Pandore card's PipeWire node; its name carries the board's USB serial.
pandore_source() {
    pactl list short sources 2>/dev/null | awk '$2 ~ /^alsa_input\.usb-Hephaestus_Labs_Pandore/ {print $2; exit}'
}

# ---------------------------------------------------------------------------------------------
do_deps() {
    step "Build tools"
    local need=() cmd pkg
    for pair in git:git curl:curl gcc:base-devel make:base-devel makepkg:base-devel cmake:cmake \
                ninja:ninja gh:github-cli notify-send:libnotify pactl:libpulse; do
        cmd=${pair%%:*}; pkg=${pair#*:}
        command -v "$cmd" >/dev/null || need+=("$pkg")
    done
    if [ ${#need[@]} -gt 0 ]; then
        sudo pacman -S --needed --noconfirm $(printf '%s\n' "${need[@]}" | sort -u)
    fi
    ok "git, base-devel, cmake, ninja, github-cli, libnotify, libpulse"
}

# ---------------------------------------------------------------------------------------------
do_stack() {
    local first=0
    pacman -Q pandore >/dev/null 2>&1 || first=1
    if [ "$NO_STACK" -eq 1 ] || { [ "$first" -eq 0 ] && [ "$FORCE_STACK" -eq 0 ]; }; then
        step "Pandore stack"
        ok "installed: $(pacman -Q pandore 2>/dev/null || echo 'no') (--stack rebuilds it from $STACK_REF)"
        return
    fi
    step "Pandore stack from 677_pandore $STACK_REF"
    git ls-remote "$STACK_REPO" HEAD >/dev/null 2>&1 \
        || die "no access to $STACK_REPO: add this machine's SSH key to gitlab.artificiel.org"
    if [ ! -d "$STACK_DIR/.git" ]; then
        mkdir -p "$(dirname "$STACK_DIR")"
        git clone "$STACK_REPO" "$STACK_DIR"
    fi
    git -C "$STACK_DIR" fetch -q origin
    local sha cache recipe
    sha=$(git -C "$STACK_DIR" rev-parse "origin/$STACK_REF") || die "no branch $STACK_REF in 677_pandore"
    cache="${XDG_CACHE_HOME:-$HOME/.cache}/pandore-pkg"
    recipe="$cache/recipe-bringup"
    mkdir -p "$recipe"
    for f in PKGBUILD pandore.install; do
        git -C "$STACK_DIR" show "$sha:packaging/arch/$f" > "$recipe/$f"
    done
    # Build exactly that commit: makepkg would otherwise take the clone's default branch.
    sed -i -E "s|git\+\\\$\{PANDORE_GIT:-[^}]*\}|git+file://$STACK_DIR#commit=$sha|" "$recipe/PKGBUILD"
    grep -q "#commit=$sha" "$recipe/PKGBUILD" || die "could not pin the PKGBUILD source to $sha"
    ( cd "$recipe" && BUILDDIR="$cache/build" PKGDEST="$cache" SRCDEST="$cache/src" \
        makepkg -sif --noconfirm --needed )
    ok "$(pacman -Q pandore pandore-firmware pandore-devkit | tr '\n' ' ')"

    # Flashing an RP2350 copies a .uf2 onto its BOOTSEL drive, which needs usb_storage: after a
    # kernel update without a reboot, the running kernel's modules are gone and that drive never
    # appears (the chip then waits in BOOTSEL until flashed or power-cycled).
    if [ ! -d "/usr/lib/modules/$(uname -r)" ]; then
        warn "the running kernel ($(uname -r)) has no modules installed: reboot, then run"
        warn "  $( [ "$first" -eq 1 ] && echo 'sudo pandore-setup' || echo 'sudo pandore-flash' )"
        return
    fi
    if [ "$first" -eq 1 ]; then
        sudo pandore-setup
    else
        sudo pandore-flash
    fi
}

# ---------------------------------------------------------------------------------------------
# name repo binary
APPS=("phasma Phasma phasma" "essaim essaim essaim" "res res res_web")

build_app() {
    local name=$1 repo=$2 bin=$3 src wt sha out
    src="$INSTR/src/$repo"; wt="$INSTR/wt/$repo"
    if [ ! -d "$src/.git" ]; then
        mkdir -p "$INSTR/src"
        gh repo clone "$GH_OWNER/$repo" "$src" -- -q
    fi
    git -C "$src" fetch -q origin
    git -C "$src" rev-parse -q --verify "origin/$APPS_REF" >/dev/null || die "$repo has no branch $APPS_REF"

    # Build from a worktree at $APPS_REF, so the clone in src/ stays on whatever you work on.
    if [ ! -e "$wt/.git" ]; then
        mkdir -p "$INSTR/wt"
        git -C "$src" worktree add -q --detach "$wt" "origin/$APPS_REF"
    elif [ -n "$(git -C "$wt" status --porcelain --untracked-files=no)" ]; then
        warn "$repo: $wt has local changes, building it as it is"
    elif git -C "$wt" symbolic-ref -q HEAD >/dev/null; then
        git -C "$wt" merge -q --ff-only "origin/$APPS_REF" 2>/dev/null \
            || warn "$repo: $wt's branch has diverged from origin/$APPS_REF, building it as it is"
    else
        git -C "$wt" checkout -q --detach "origin/$APPS_REF"
    fi

    sha=$(git -C "$wt" rev-parse --short HEAD)
    out="$BUILDS/$name-linux-$sha"
    if [ -x "$out/$bin" ] && [ "$REBUILD" -eq 0 ]; then
        ok "$repo $sha already built: $out"
        return
    fi
    [ -f "$wt/vendor/miniaudio.h" ] || bash "$wt/vendor/fetch.sh" >/dev/null
    cmake -S "$wt" -B "$wt/build-linux" -DCMAKE_BUILD_TYPE=Release > "$wt/build-linux.log" 2>&1 \
        && cmake --build "$wt/build-linux" -j"$(nproc)" >> "$wt/build-linux.log" 2>&1 \
        || die "$repo: build failed, see $wt/build-linux.log"

    # The package: the binary with its gui/ and config/ beside it, as the instrument expects.
    # A folder that already exists keeps its config/ (settings saved from the panel).
    mkdir -p "$out"
    cp -p "$wt/build-linux/$bin" "$out/"
    cp -rp "$wt/gui" "$out/"
    [ -d "$out/config" ] || cp -rp "$wt/config" "$out/"
    cp -p "$wt/packaging/linux/run.sh" "$wt/packaging/linux/README.txt" "$out/" 2>/dev/null || true
    [ "$name" = phasma ] && mkdir -p "$out/state/pool"
    ok "$repo $sha built: $out"
}

do_apps() {
    step "Instruments from $APPS_REF"
    gh auth status >/dev/null 2>&1 || die "GitHub: run 'gh auth login' first (the instruments' repos are private)"
    for a in "${APPS[@]}"; do build_app $a; done
}

# ---------------------------------------------------------------------------------------------
do_banc() {
    step "Spatif and its test bench"
    local sp="$INSTR/spatif" out
    out="$sp/build-pandore"
    if [ ! -d "$sp/.git" ]; then
        gh auth status >/dev/null 2>&1 || die "GitHub: run 'gh auth login' first (spatif is private)"
        gh repo clone "$GH_OWNER/spatif" "$sp" -- -q -b "$SPATIF_REF"
    fi
    if [ -x "$out/rel/banc" ] && [ -x "$out/rel/spatif_web" ] && [ "$REBUILD" -eq 0 ]; then
        ok "already built: $out/rel/spatif_web and $out/rel/banc"
        return
    fi
    # miniaudio, and dataflou 9.3 (Spatif is a node of the mesh)
    { [ -f "$sp/vendor/miniaudio.h" ] && [ -d "$sp/vendor/dataflou-cpp" ]; } || bash "$sp/vendor/fetch.sh" >/dev/null
    mkdir -p "$out"
    cmake -S "$sp" -B "$out/rel" -G Ninja -DCMAKE_BUILD_TYPE=Release > "$out/banc-build.log" 2>&1 \
        && cmake --build "$out/rel" --target spatif_web banc >> "$out/banc-build.log" 2>&1 \
        || die "spatif: build failed, see $out/banc-build.log"
    mkdir -p "$out/banc-rapports"
    ok "built: $out/rel/spatif_web and $out/rel/banc"
}

# ---------------------------------------------------------------------------------------------
do_audio() {
    step "Pandore Input 1 / Input 2"
    local source dst tmp
    source=$(pandore_source)
    if [ -z "$source" ]; then
        warn "no Pandore audio card in PipeWire (is the Teensy up?): skipped, run --only audio later"
        return
    fi
    dst="$HOME/.config/pipewire/pipewire.conf.d/60-pandore-inputs.conf"
    tmp=$(mktemp)
    sed "s|@PANDORE_SOURCE@|$source|g" "$HERE/pipewire/60-pandore-inputs.conf.in" > "$tmp"
    if [ -f "$dst" ] && cmp -s "$tmp" "$dst"; then
        rm -f "$tmp"; ok "already set up ($source)"
        return
    fi
    mkdir -p "$(dirname "$dst")"
    mv "$tmp" "$dst"
    warn "restarting PipeWire: running audio apps lose their stream (restart them)"
    systemctl --user restart pipewire pipewire-pulse wireplumber
    sleep 2
    if pactl list short sources | grep -q pandore_input_2; then
        ok "Pandore Input 1 (left) and Pandore Input 2 (right) added"
    else
        warn "the two inputs did not appear: journalctl --user -u pipewire"
    fi
}

# ---------------------------------------------------------------------------------------------
desktop_entry() {   # file name comment arg icon
    cat > "$1" <<EOF
[Desktop Entry]
Type=Application
Name=$2
Comment=$3
Exec=$INSTR/bin/pandore-launch $4
Icon=$INSTR/icons/$5.png
Terminal=false
Categories=AudioVideo;Audio;
EOF
    chmod +x "$1"
}

do_desktop() {
    step "Launcher and icons"
    install -Dm755 "$HERE/bin/pandore-launch" "$INSTR/bin/pandore-launch"
    mkdir -p "$INSTR/icons"
    cp "$HERE"/icons/*.png "$INSTR/icons/"
    local desk apps
    desk=$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")
    apps="$HOME/.local/share/applications"
    mkdir -p "$desk" "$apps"
    # file-stem | name | comment | launcher argument | icon
    while IFS='|' read -r stem name comment arg icon; do
        desktop_entry "$desk/$stem.desktop"         "$name" "$comment" "$arg" "$icon"
        desktop_entry "$apps/pandore-$arg.desktop" "$name" "$comment" "$arg" "$icon"
    done <<'EOF'
Phasma|Phasma|Live-input drum machine on the Pandore (stops the other instruments)|phasma|phasma
Essaim|Essaim|Essaim on the Pandore (stops the other instruments)|essaim|essaim
Res|Res|Res on the Pandore (stops the other instruments)|res|res
Pandore-daemon|Pandore daemon|The Pandore daemon's diagnostic page (encoder, IMU, screen, pins)|daemon|pandore-daemon
Banc-d-essai|Banc d'essai audio|Spatif's audio test bench for the Pandore|banc|banc
Spatif|Spatif|Spatialization, mixing and mastering of the ensemble (runs beside the instruments)|spatif|spatif
EOF
    command -v update-desktop-database >/dev/null && update-desktop-database -q "$apps" || true
    ok "6 icons on $desk and in the application menu (Plasma may ask to trust each one on first click)"
}

# ---------------------------------------------------------------------------------------------
do_skill() {
    step "Claude Code skill /pandore-audio"
    local dst="$HOME/.claude/skills/pandore-audio/SKILL.md"
    if [ -f "$dst" ] && cmp -s "$HERE/skills/pandore-audio/SKILL.md" "$dst"; then
        ok "already installed: $dst"
        return
    fi
    install -Dm644 "$HERE/skills/pandore-audio/SKILL.md" "$dst"
    ok "installed: $dst (the audio work on the Pandore, for Claude Code)"
}

# ---------------------------------------------------------------------------------------------
echo "Pandore bringup · stack $STACK_REF · instruments $APPS_REF · into $INSTR"
for s in $ALL_STEPS; do
    wanted "$s" && "do_$s"
done
echo
ok "done. Double-click an icon on the desktop; one instrument runs at a time."

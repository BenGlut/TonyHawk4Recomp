#!/bin/bash
# player.sh <kit.zip> <new folder> <setup|play|level|state|reload|look|soak>: what a new player does with the kit, in a hidden window and silent (Crash Bash's player.sh).
#  setup  unzip, open the program, click Generate & rebuild (at SETUP_CLICK="x,y"; "none" = only a picture of the window), wait until the built game
#         opens by itself (PROBE=1: only the clicks and their pictures); then the two checks of a player build (no recorders, C50; the overlay toolchain is there, C67)
#  play   the built program: into the first level; a career saved on the memory card; restarted, the save loaded
#  state  a save state in slot 1, in the level; reload: that state loaded, then the saved career (the two after an update)
#  look   the built program with HD on: its share of HD draws, and the pause screen with the two ditherings (dither_shot.py)
#  soak   the built program: 30 minutes (SOAK_MIN) at normal speed, the player's own video settings (start it as <game>-soak)
#  OVER=1 setup: the zip over the folder as it is (an update: programs, saves and settings stay)
# Pictures and logs in logs/player. DISC=2 in front: the English edition. Heavy: tools/heavy_lock.sh or shared/pool.py.
Z="$1"; K="$2"; M="$3"; [ -n "$M" ] || { sed -n 2,8p "$0"; exit 2; }
[ -f "$Z" ] && Z="$(cd "$(dirname "$Z")" && pwd)/$(basename "$Z")"
source "$(dirname "$0")/env.sh"; L="$W/logs/player"; mkdir -p "$L"; export GAME_PORT="${GAME_PORT:-4386}"
# ISO_ROOT=<a folder that holds ISO/>: a run from a folder of its own, without discs (beside another job of this game)
case "$DISC" in 2) SUB=Europe/ ;; 3) SUB=USA/ ;; *) SUB= ;; esac; CUE="${ISO_ROOT:-$W}/ISO/$SUB"; CUE="$(ls "$CUE"*.cue | head -1)"; : "${SETUP_CLICK:=309,547 374,781}"; [ "$SETUP_CLICK" = none ] && SETUP_CLICK=""
export SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_VSYNC=0 LNG_FORCE_USABLE_BOUNDS=1920x1080
command -v caffeinate >/dev/null && { caffeinate -u -t 5; caffeinate -d -i -w $$ >/dev/null 2>&1 & disown; }     # with a sleeping screen the launcher draws nothing and gets no click
R=""; trap '[ -n "$R" ] && kill $R 2>/dev/null' EXIT
listening() { lsof -nP -iTCP:$GAME_PORT -sTCP:LISTEN >/dev/null 2>&1; }
game() { # <name> <script> [arguments]: the built program with the player's settings and saves, one route, then stopped
  local n="$1"; shift; for _ in $(seq 240); do listening || break; sleep 0.5; done; listening && { echo "port $GAME_PORT is in use"; exit 1; }
  rm -rf logs/shots; mkdir -p logs/shots
  ( cd "$K/build-release" && PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 exec ./$EXE --no-launcher --hidden-window --disc "$CUE" --debug-port $GAME_PORT ) > "$L/$n.log" 2>&1 & R=$!
  for _ in $(seq 120); do listening && break; kill -0 $R 2>/dev/null || break; sleep 0.5; done
  "$PY" tools/run/"$@" > "$L/$n.txt" 2>&1; local c=$?; kill $R 2>/dev/null; wait $R 2>/dev/null; R=""
  rm -rf "$L/$n"; cp -R logs/shots "$L/$n"; echo "$n: exit $c"; [ $c = 0 ] || { tail -8 "$L/$n.txt" | cut -c1-300; grep -v 'overflow dropped' "$L/$n.log" | tail -5 | cut -c1-300; exit 1; }
}
case "$M" in
setup) # the PATH of a player whose Terminal sees the tools README asks for (this computer's login shell may not)
  : "${KIT_PATH:=$(echo "$PATH" | tr ':' '\n' | grep -v "^$W/work/bin" | paste -sd: -)}"; [ -n "${OVER:-}" ] || rm -rf "$K"; mkdir -p "$K" && unzip -oq "$Z" -d "$K" || exit 1; K="$(cd "$K" && pwd)"; echo "zip $(basename "$Z") $(shasum -a 256 "$Z" | cut -c1-16)"; T=$(date +%s)
  # SETUP_CLICK: one or several places, in the order of the wizard's buttons; a picture after each
  S="wait:120;shot:$L/setup1.png"; n=1; for c in $SETUP_CLICK; do n=$((n+1)); S="$S;click:$c;wait:600;shot:$L/setup$n.png"; done
  if [ -n "$SETUP_CLICK" ] && [ -z "${PROBE:-}" ]; then S="$S;wait:54000"; else S="$S;quit"; fi
  ( cd "$K" && exec env -i PSX_VSYNC=0 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" LNG_FORCE_USABLE_BOUNDS=1920x1080 \
      LNG_TEST_HIDDEN=1 LNG_SCRIPT="$S" CUE="$CUE" EXE="$EXE" KIT_PATH="$KIT_PATH" zsh -lc 'export PATH="$KIT_PATH"; echo "python3: $(python3 --version)"; exec ./$EXE --disc "$CUE"' ) > "$L/setup.log" 2>&1 & R=$!
  { [ -z "$SETUP_CLICK" ] || [ -n "${PROBE:-}" ]; } && { wait $R; R=""; tail -3 "$L/setup.log" | cut -c1-200; exit 0; }
  for i in $(seq 360); do sleep 5; grep -q "game config .*build-release" "$L/setup.log" && break; kill -0 $R 2>/dev/null || break
    [ $i = 36 ] && [ ! -d "$K/build-release" ] && { echo "nothing is being built after 3 minutes: see the logs/player/setup pictures"; break; }; done; sleep 10
  grep -q "game config .*build-release" "$L/setup.log" || { echo "FAILED: the game's window did not open"; tail -8 "$L/setup.log" | cut -c1-300; exit 1; }
  echo "built, and the game's window opened by itself: $(( $(date +%s) - T )) s"; kill $R 2>/dev/null; wait $R 2>/dev/null; R=""; pkill -f "$K/build-release/"
  P="$K/build-release/$EXE"; ls -l "$P"; du -sh "$K" "$K/build-release"
  LC_ALL=C grep -aq 'histories are unavailable in player builds' "$P" && ! LC_ALL=C grep -aq 'underrun BEGIN' "$P" && echo "player build: no recorders" || { echo "FAILED: recorders in the program"; exit 1; }
  [ -x "$K/build-release/overlay_toolchain/python/bin/python3" ] && echo "overlay toolchain: there" || { echo "FAILED: no overlay toolchain (C67)"; exit 1; } ;;
play) K="$(cd "$K" && pwd)"; game level route_level.py; game save route_end.py "START UP CROSS UP UP CROSS CROSS CROSS CROSS CROSS CROSS"; game load route_load.py
  find "$K" -name '*.mcd' -exec ls -l {} \; ;;
level) K="$(cd "$K" && pwd)"; game level route_level.py ;;   # into the first level only
look) K="$(cd "$K" && pwd)"; export HIRES=1; game look dither_shot.py; grep -h 'HD:\|dithering' "$L/look.txt" ;;
state) K="$(cd "$K" && pwd)"; game state route_state.py save ;;   # a save state in slot 1, in the level
reload) K="$(cd "$K" && pwd)"; game stateload route_state.py load; game load route_load.py ;;   # after an update: the old state and the old career
soak) K="$(cd "$K" && pwd)"; export SDL_AUDIO_DUMMY_TIMESCALE=0.957
  if [ "${SOUND:-}" = real ]; then   # the computer's own sound device, the player's volume at 0 for the run (the dummy device drops samples that mean nothing)
    unset SDL_AUDIO_DRIVER SDL_AUDIODRIVER; F="$K/build-release/settings.toml"; touch "$F"; cp "$F" "$L/settings.before"
    "$PY" -c 'import re, sys; p = sys.argv[1]; s = open(p).read(); s, n = re.subn(r"(?m)^volume *=.*$", "volume = 0", s); open(p, "w").write(s if n else (s.replace("[audio]", "[audio]\nvolume = 0") if "[audio]" in s else s + "\n[audio]\nvolume = 0\n"))' "$F"
  fi
  uptime; game soak soak.py "${SOAK_MIN:-30}"; uptime; grep -v '^ ' "$L/soak.txt" | grep 'minutes,\|sound output\|unknown\|interpreter\|FAILED' | cut -c1-400
  [ "${SOUND:-}" != real ] || cp "$L/settings.before" "$K/build-release/settings.toml" ;;
*) sed -n 2,8p "$0"; exit 2 ;;
esac

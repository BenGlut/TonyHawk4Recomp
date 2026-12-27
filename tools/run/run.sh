#!/bin/bash
# run.sh <build folder> <script.py> [arguments]: start the game hidden and silent on port 4385 with its own memory cards, run the script, stop the game.
# A game run is heavy: tools/heavy_lock.sh thps4-first tools/run/run.sh build-release tools/run/first_run.py
# Started over SSH the game may get no window: it is then started again with --headless. The pictures come from the game's video memory, and it runs
# as fast as it can: no speed measured there counts. GAME_WINDOW=--headless asks for that at once.
# PSX_VSYNC=0: with the screen of the computer asleep, a picture that waits for the screen never comes and the game stops after a few frames.
# SOUND=real: the computer's sound device with the volume at 0, for a measure of the sound: the stand-in device (dummy) reads it at its own
# pace and reports dropped samples that mean nothing.
# PSX_X_INPUT_INJECT_FULL=1: the script may plug the pads in; without it a computer with no pad gives the game none.
source "$(dirname "$0")/env.sh"; DIR="$1"; SCRIPT="$2"; shift 2
listening() { lsof -nP -iTCP:4385 -sTCP:LISTEN >/dev/null 2>&1; }
listening && { echo "port 4385 is in use"; exit 1; }     # before anything is removed: another run of ours may be playing
rm -rf logs/shots logs/walk; mkdir -p logs/shots saves-test
export PSX_VSYNC=0 PSX_X_INPUT_INJECT_FULL=1 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_DEBUG_SERVER=1
if [ -z "${PLAYER_VIDEO:-}" ]; then          # PLAYER_VIDEO=1: a new player's video settings (4x), for the measures that decide a release
  export PSX_INTERNAL_RESOLUTION="${IR:-native}" PSX_AA_MODE=off
  [ -n "${IR:-}" ] || export PSX_SUPERSAMPLE=1.0             # IR=4x: draw at four times the console's resolution (film, pictures)
fi
# The stand-in device sleeps whole milliseconds and the system adds about one: at its own setting it takes 94.5 % of the sound (measured on
# a Mac mini M4), so a gap could never show. SDL_AUDIO_DUMMY_TIMESCALE makes it sleep 22 ms for 23.2 ms of sound.
export SDL_AUDIO_DUMMY_TIMESCALE="${SDL_AUDIO_DUMMY_TIMESCALE:-0.957}"
S="$DIR/settings.toml"; MUTED=""; rm -f logs/settings.before
if [ "${SOUND:-}" = real ]; then
  unset SDL_AUDIO_DRIVER SDL_AUDIODRIVER; [ -f "$S" ] && cp "$S" logs/settings.before; printf '[audio]\nvolume = 0\n' > "$S"; MUTED=1
fi
restore() { [ -n "$MUTED" ] || return 0; if [ -f logs/settings.before ]; then mv logs/settings.before "$S"; else rm -f "$S"; fi; }
# A compiler the game started for itself keeps the debug port open after the game has stopped: the next run waits for the port here.
free_port() { for _ in $(seq 240); do listening || return 0; sleep 0.5; done; echo "port 4385 is still in use after the game stopped"; }
G=""; trap '[ -n "$G" ] && { kill $G 2>/dev/null; wait $G 2>/dev/null; free_port; }; restore' EXIT
start() {                                   # 0 = the game runs and its debug server listens
  echo "window: $1"
  ( cd "$DIR" && exec ./$EXE --no-launcher "$1" --game $CFG --disc "$W/$CUE" --memcard-dir "$W/saves-test" --debug-port 4385 ) > logs/game.log 2>&1 &
  G=$!
  for _ in $(seq 120); do listening && return 0; kill -0 $G 2>/dev/null || return 1; sleep 0.5; done
  return 1
}
MODE="${GAME_WINDOW:---hidden-window}"
if ! start "$MODE"; then
  echo "the game did not start:"; tail -5 logs/game.log; cp logs/game.log logs/game-first-try.log
  [ "$MODE" = --headless ] && exit 1
  kill $G 2>/dev/null; wait $G 2>/dev/null; start --headless || { tail -20 logs/game.log; exit 1; }
fi
"$PY" "$SCRIPT" "$@"; RC=$?
# The next run empties logs/shots: this run's pictures stay in logs/kept/<edition>-<script> until the same script runs again.
KEEP="logs/kept/$DISC-$(basename "$SCRIPT" .py)"; rm -rf "$KEEP"; mkdir -p logs/kept; cp -R logs/shots "$KEEP"
tail -20 logs/game.log; exit $RC

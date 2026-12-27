#!/bin/bash
# run.sh <build folder> <script.py> [arguments]: start the game hidden and silent on port 4385 with its own memory cards, run the script, stop the game.
# A game run is heavy: tools/heavy_lock.sh thps4-first tools/run/run.sh build-release tools/run/first_run.py
# Started over SSH the game may get no window: it is then started again with --headless. The pictures come from the game's video memory, and it runs
# as fast as it can: no speed measured there counts. GAME_WINDOW=--headless asks for that at once.
# PSX_VSYNC=0: with the screen of the computer asleep, a picture that waits for the screen never comes and the game stops after a few frames.
# PSX_X_INPUT_INJECT_FULL=1: the script may plug the pads in; without it a computer with no pad gives the game none.
source "$(dirname "$0")/env.sh"; DIR="$1"; SCRIPT="$2"; shift 2; rm -rf logs/shots logs/walk; mkdir -p logs/shots saves-test
export PSX_VSYNC=0 PSX_X_INPUT_INJECT_FULL=1 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy PSX_DEBUG_SERVER=1 PSX_INTERNAL_RESOLUTION=native PSX_SUPERSAMPLE=1.0 PSX_AA_MODE=off
listening() { lsof -nP -iTCP:4385 -sTCP:LISTEN >/dev/null 2>&1; }
listening && { echo "port 4385 is in use"; exit 1; }     # before anything is removed: another run of ours may be playing
G=""; trap '[ -n "$G" ] && { kill $G 2>/dev/null; wait $G 2>/dev/null; }' EXIT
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

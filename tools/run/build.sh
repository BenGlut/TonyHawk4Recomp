#!/bin/bash
# build.sh [measure]: the program, in build-release/. Heavy: start it with tools/heavy_lock.sh thps4-build tools/run/build.sh
# measure: a second, slower program in build-measure/, whose debug server counts calls (tools/run/measure.py needs it).
set -eo pipefail
source "$(dirname "$0")/env.sh"
DIR=build-release; EXTRA=("--cmake-extra=-DPython3_EXECUTABLE=$PY"); [ "$1" = measure ] && { DIR=build-measure; EXTRA+=(--cmake-extra=-DPSX_DEBUG_TOOLS=ON); }
T=$(date +%s)
"$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir $DIR --exe-basename Tony_Hawk_s_Pro_Skater_4 --no-pgo --no-toolchain-download "${EXTRA[@]}" 2>&1 | tee logs/$DIR.log | tail -40
[ "$(stat -f %m $DIR/Tony_Hawk_s_Pro_Skater_4)" -ge "$T" ] || { echo "$DIR/Tony_Hawk_s_Pro_Skater_4 is not new" >&2; exit 1; }
echo "BUILD done"

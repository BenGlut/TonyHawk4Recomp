#!/bin/bash
# build.sh [measure]: the program, in build-release/. Heavy: start it with tools/heavy_lock.sh thps4-build tools/run/build.sh
# measure: a second, slower program in build-measure/, whose debug server counts calls (tools/run/measure.py needs it).
set -eo pipefail
source "$(dirname "$0")/env.sh"
DIR=build-release; EXTRA=("--cmake-extra=-DPython3_EXECUTABLE=$PY"); [ "$1" = measure ] && { DIR=build-measure; EXTRA+=(--cmake-extra=-DPSX_DEBUG_TOOLS=ON); }
T=$(date +%s)
"$PY" psxrecomp/psxrecomp_cli.py rebuild --config $CFG --target $TARGET --project-root . --build-dir $DIR --exe-basename $EXE --no-pgo --no-toolchain-download "${EXTRA[@]}" 2>&1 | tee logs/$DIR-$DISC.log | tail -40
[ "$(stat -f %m $DIR/$EXE)" -ge "$T" ] || { echo "$DIR/$EXE is not new" >&2; exit 1; }
echo "BUILD done"

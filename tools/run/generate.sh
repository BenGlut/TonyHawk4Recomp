#!/bin/bash
# generate.sh: the game's C from the owner's disc (ISO/). Heavy: start it with tools/heavy_lock.sh thps4-gen tools/run/generate.sh
set -eo pipefail
source "$(dirname "$0")/env.sh"
"$PY" psxrecomp/psxrecomp_cli.py verify-disc --config $CFG --project-root . --disc "$CUE" 2>&1 | tee logs/verify$DISC.log
"$PY" psxrecomp/psxrecomp_cli.py generate --config $CFG --project-root . --disc "$CUE" --no-toolchain-download 2>&1 | tee logs/generate$DISC.log
out=generated; [ "$DISC" = 1 ] || out=generated-disc$DISC
ls $out | head; echo "GENERATE done"

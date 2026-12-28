#!/bin/bash
# farm.sh <job>: what one job of shared/pool.py does on a Mac mini: both programs from the discs there, then its runs. The pictures of each run stay in
# logs/kept/<DISC>-<script>, the reports in logs/farm-*.txt. Each job has a machine of its own: they share the folder, the port and the saves.
#   wide   16:9 with HD at 4x: career, level, end of the run, save; then two players       routes   English level; 4:3 with HD at 4x: the same two runs
cd "$(dirname "$0")/../.." || exit 1; mkdir -p logs
C=psxrecomp/recompiler/build/CMakeCache.txt; [ ! -f $C ] || grep -q "CMAKE_HOME_DIRECTORY:INTERNAL=$PWD/" $C || rm -rf psxrecomp/recompiler/build    # copied from another computer
for d in $(sed -n 's/^  \([0-9]\)) CFG=.*/\1/p' tools/run/env.sh); do      # every disc of env.sh
  DISC=$d tools/run/generate.sh > logs/farm-gen$d.txt 2>&1 && DISC=$d tools/run/build.sh > logs/farm-build$d.txt 2>&1 || { echo "disc $d: not built"; tail -15 logs/farm-gen$d.txt logs/farm-build$d.txt; exit 1; }
done
grep -l 'will run interpreted' logs/farm-build*.txt && { echo "the overlay compiler was not made"; exit 1; }
bad=0; run() { n=$1; shift; "$@" > logs/farm-$n.txt 2>&1; rc=$?; echo "$n: exit $rc"; [ $rc = 0 ] || { bad=1; grep -E 'FAIL|Traceback|Error' logs/farm-$n.txt | head -5; }; }
SAVE="START UP CROSS UP UP CROSS CROSS CROSS CROSS CROSS CROSS"; R="tools/run/run.sh build-release"
case "$1" in
  wide) run wide-end env WIDE=1 GAME_HD=work/hd2 IR=4x $R tools/run/route_end.py "$SAVE"; run wide-two env WIDE=1 GAME_HD=work/hd2 IR=4x $R tools/run/route_two.py ;;
  routes) run english env DISC=2 $R tools/run/route_level.py; run end env GAME_HD=work/hd2 IR=4x $R tools/run/route_end.py "$SAVE"; run two env GAME_HD=work/hd2 IR=4x $R tools/run/route_two.py
    run score env $R tools/run/score.py; rm -rf logs/kept/1-route_two/score; mv logs/kept/1-score logs/kept/1-route_two/score ;;
  *) echo "wide or routes"; exit 2 ;;
esac
exit $bad

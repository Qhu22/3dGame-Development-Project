#!/bin/bash
# run.sh <filter> [noexport nosheet]   builds pieces and prints a short table
S="/c/Users/정준혁/AppData/Local/Temp/claude/s/770271308053/scratchpad"; export VSCRATCH="$(cygpath -m $S)" PYTHONUTF8=1
python -X utf8 $S/tools/vt.py blend harbour "$(cygpath -m "$(dirname "$(realpath "$0")")")/build.py" "$(cygpath -m $S)/shots/harbour" "$@" 2>&1 | grep -v "^Blender\|^Info\|^$\|render  \|FBX\|export "

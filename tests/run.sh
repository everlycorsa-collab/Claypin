#!/bin/bash
# Проходит уровень семью сценариями сразу и складывает кадры в tests/shots.
# GODOT=путь/к/Godot_console.exe bash tests/run.sh [full edge ...]
cd "$(dirname "$0")/.."
G=${GODOT:-godot}
mkdir -p tests/shots
export SHOTS=$(cygpath -m "$PWD/tests/shots" 2>/dev/null || echo "$PWD/tests/shots")
timeout 100 "$G" --headless --path godot --import 2>&1 | grep -i error
for t in ${@:-full edge tun2 va vb vs vl}; do
  (r=$(timeout 100 "$G" --path godot --resolution 1280x720 -s "$PWD/tests/$t.gd" 2>&1 | grep -E 'ERROR|at:|DONE|TIMEOUT|FAIL'); echo "$t: ${r:-НЕТ ОТВЕТА}") &
done
wait

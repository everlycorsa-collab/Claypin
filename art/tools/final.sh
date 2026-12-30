cd "$(dirname "$0")"  # чистовая съёмка всех картинок по очереди, около 11 минут
r(){ s=$SECONDS; SAMPLES=$3 bash bl.sh -P ../$1.py -- $2 2>&1 | grep -E '^\w*Error|line [0-9]+, in'; echo "$1 $2 $((SECONDS-s))s"; }
r server_room parts 24; r closeups shelf 12; r lobby room 18; r server_room room 18; r closeups cabinet 12; r closeups laptop 12; r closeups monitor 12; echo queue-done

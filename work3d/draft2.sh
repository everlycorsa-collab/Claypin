cd "$(dirname "$0")"; F='^\w*Error|line [0-9]+, in'
r(){ bash bl.sh -P ../Claypin/art/$1.py -- $2 2>&1 | grep -E "$F"; }
mkdir -p t1 t2; (export TEMP=$(cygpath -w $PWD/t1); r lobby room) & (export TEMP=$(cygpath -w $PWD/t2); r server_room room) & wait
bash bl.sh -P pair.py 2>&1 | grep CMP; bash bl.sh -P warpspots.py 2>&1 | grep -E 'SPOT|Error'

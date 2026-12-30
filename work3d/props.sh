cd "$(dirname "$0")"; run(){ bash bl.sh -P ../Claypin/art/props.py -- $1 2>&1 | grep -iE 'error|line [0-9]' | grep -v Deprec; }
(run shelf; run small) & (run cabinet; run laptop; run monitor) & wait
C=../Claypin/godot/assets/closeups; ls -la $C

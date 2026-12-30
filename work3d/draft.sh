cd "$(dirname "$0")"; bash bl.sh -P ../Claypin/art/server_room.py -- room 2>&1 | grep -E '^\w*Error|line [0-9]+, in'
bash bl.sh -P pair.py 2>&1 | grep -E 'CMP|^\w*Error'

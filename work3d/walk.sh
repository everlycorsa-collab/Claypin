for g in "walk0 walk1 walk2" "walk3 walk4 walk5" "walk6 walk7"; do (bash bl.sh -P claypin.py -- $g 2>&1 | grep -iE 'error|line [0-9]') & done; wait
bash bl.sh -P sheet.py -- out/walk.png 4 out/walk_{1,2,3,4,5,6,7,8}.png 2>&1 | grep -iE 'error|line'

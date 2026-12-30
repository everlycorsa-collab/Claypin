R=../Claypin/assets/source
(bash bl.sh -P claypin.py -- main 2>&1 | grep -iE 'error|line [0-9]') & (bash bl.sh -P claypin.py -- hi 2>&1 | grep -iE 'error|line [0-9]') & wait
bash bl.sh -P sheet.py -- out/cmp.png 4 $R/ClayPin_Main_View.webp out/main.png $R/hi.webp out/hi.png 2>&1 | grep -iE 'error|line'

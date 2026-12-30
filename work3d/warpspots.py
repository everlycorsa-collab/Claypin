import sys; sys.path.insert(0,"../Claypin/art")
from rooms import *
for n,px,py,y in (("FAN",2160,270,2.8),("SLATE",2160,640,2.5),("DRIP",3010,690,1.0),("BUCKET",3010,870,.9),("BOX",2590,700,2.0),("RACK",1960,820,.4)): print("SPOT",n,pixel(warp(at(px,py,y))))
import lobby
for n,px,py,o in (("HINT0",420,525,.9),("HINT3",588,525,.9),("TERM",3135,740,3),("SHELF",1022,500,.6),("CAB",2885,640,.6),("LAPTOP",838,740,3.8),("DOOR",1647,724,.6)): print("SPOT",n,pixel(warp(lobby.on_wall(px,py,o))))

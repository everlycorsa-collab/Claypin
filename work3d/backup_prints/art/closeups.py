"""Крупные планы из props.py, вылепленные так же, как комнаты.

blender -b --factory-startup -P art/closeups.py -- shelf|cabinet|laptop|monitor
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rooms
from rooms import *

start()
rooms.ZOOM, rooms.LUMP = 2.4, 0.35
flat = lambda c, size, m, R=I, power=0.13, puff=0.02: brick(c, size, m, R, power, puff)
props.brick = flat
props.text = lambda s, c, size, m, R=I, *a, **k: text(s, c, size, m, R)
props.mat = lambda name, rgb, dark=0.7, rough=0.55, **k: hand("mini_" + name, rgb, max(dark, 0.7), rough)
props.wood = lambda name="wood", *a, **k: timber(name == "wood_v")
props.plaster = lambda: hand("wall", WALL, 0.80, 0.65, (0.55, 1, 1.5), dents=0.85)
getattr(props, sys.argv[sys.argv.index("--") + 1])()

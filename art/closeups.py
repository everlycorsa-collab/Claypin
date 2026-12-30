"""Крупные планы из props.py, вылепленные так же, как комнаты.

blender -b --factory-startup -P art/closeups.py -- shelf|cabinet|laptop|monitor
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rooms
from rooms import *

start()
rooms.ZOOM = 1.6
flat = lambda c, size, m, R=I, power=0.13, puff=0.02: brick(c, size, m, R, power, puff)
props.brick = flat
props.text = lambda s, c, size, m, R=I, *a, **k: text(s, c, size, m, R, 0.03, size * 0.02)
props.mat = lambda name, rgb, dark=0.7, rough=0.55, **k: hand("mini_" + name, rgb, max(dark, 0.7), rough)
props.wood = lambda name="wood", *a, **k: timber(name == "wood_v")
props.plaster = plaster
getattr(props, sys.argv[sys.argv.index("--") + 1])()

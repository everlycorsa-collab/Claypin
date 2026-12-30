"""Лобби: кривая глиняная комната. Фон и отдельные слои: дверь, проём, стол, надписи на экране.

blender -b --factory-startup -P art/lobby.py -- room|layers
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rooms
from rooms import *

LEAF = (1475, 409, 1819, 1040)     # как Door.LEAF в игре
STATUS = (330, 390, 640, 490)
DESK = (640, 620, 1080, 1184)


def depth(x):
    """Боковые стены выходят к зрителю."""
    return BACK - 0.30 * max(0.0, -10.9 - x) - 0.42 * max(0.0, x - 15.7)


def on_wall(px, py, off=0.0):
    y = BACK
    for _ in range(6):
        y = depth(at(px, py, y).x) - off
    return at(px, py, y)


LEFT, RIGHT = rot(z=16.7), rot(z=-22.8)


def shell():
    plaster_wall(depth)
    post, beam = timber(True), timber()
    for px, lean in ((728, 0.6), (1300, -0.5), (3262, -0.6)):
        c = at(px, 592, BACK - 0.4)
        brick((c.x, BACK - 0.4, 0.8), (0.66, 0.9, 11.8), post, rot(y=lean * 0.7), 0.04)
    a, b = at(728, 0, BACK).x, at(3262, 0, BACK).x
    for z, size in ((FLOOR + 0.30, (0.5, 0.66)), (5.85, (1.0, 1.15))):  # плинтус и балка
        spans = [(a, b)] if z > 0 else [(a, at(1466, 0, BACK).x), (at(1832, 0, BACK).x, at(2290, 0, BACK).x), (at(2580, 0, BACK).x, b)]
        for p, q in spans:  # у проёмов плинтуса нет
            brick(((p + q) / 2, BACK - 0.35, z), (q - p, *size), beam, power=0.25)
        brick(Vector((a - 5, depth(a - 5) - 0.35, z)), (11, *size), beam, LEFT, 0.25)
        brick(Vector((b + 5, depth(b + 5) - 0.35, z)), (11, *size), beam, RIGHT, 0.25)
    for px in (980, 1700, 2350, 2950):  # торцы балок потолка
        brick(at(px, 40, 1.9), (0.7, 1.6, 0.62), hand("bark", BARK), rot(y=(px % 7) - 3), 0.3)


def rug():
    """Половик из раскатанных колбасок."""
    tones = [hand("rug%d" % i, c) for i, c in enumerate([(146, 92, 70), (172, 134, 82), (96, 108, 98), (178, 154, 126), (112, 64, 52)])]
    order = [4, 0, 0, 1, 2, 2, 3, 0, 4, 1, 1]
    rng = np.random.default_rng(8)
    for i, k in enumerate(order):
        y = -0.55 - i * 0.34
        x0, x1 = -11.6 - 0.10 * i + rng.uniform(-0.2, 0.2), 12.4 + 0.10 * i + rng.uniform(-0.2, 0.2)
        pts = [Vector((x, y + 0.10 * noise.noise(Vector((x * 0.35, i * 0.35, 1))), FLOOR + 0.06)) for x in np.linspace(x0, x1, 26)]
        sausage(pts, 0.185, tones[k], (0, 0, 1), 12, 4, 0.03, 0.10)


def board():
    c = on_wall(355, 535, 0.35)
    L = lambda x, z, d=0.0: c + LEFT @ Vector((x, -d, z))
    brick(c, (5.9, 0.7, 5.1), hand("frame", STONE), LEFT, 0.3)
    brick(L(0, 0, 0.30), (5.0, 0.36, 4.2), hand("screen", (50, 48, 48), rough=0.45), LEFT, 0.3)
    w = [hand("wire%d" % i, q) for i, q in enumerate(WIRES)]
    f = lambda pts, m: sausage([L(x, z, 0.52) for x, z in pts], 0.085, m, (0, 1, 0), 14, 6, 0.01)
    f([(-2.1, 1.1), (-2.05, 1.55), (-1.2, 1.6), (-0.75, 1.45), (-0.7, 0.3), (-0.35, 0.2)], w[0])
    f([(-2.1, 0.55), (-1.5, 0.5), (-1.4, -0.9), (-1.0, -1.45), (-0.3, -1.4), (-0.1, -0.6)], w[2])
    f([(-2.1, -0.2), (-1.75, -0.25), (-1.0, -0.1), (-0.95, 0.75), (-0.3, 0.85)], w[3])
    for x, z, k in ((-2.15, 1.05, 0), (-0.3, 0.2, 0), (-2.15, 0.55, 2), (-0.08, -0.55, 2), (-2.15, -0.2, 3), (-0.25, 0.85, 3)):
        ball("plug", L(x, z, 0.55), 0.19, w[k], None, (1, 0.6, 1), 0.03)
    cream = hand("cream", CREAM)
    text("NETWORK", L(0.98, 1.42, 0.52), 0.46, cream, LEFT, 0.02)
    ring = [L(1.75 + 0.24 * math.cos(a), -1.35 + 0.24 * math.sin(a), 0.52) for a in np.linspace(0, math.tau, 10)]  # ключ
    sausage(ring, 0.07, w[0], seg=12, steps=5, lump=0.0)
    sausage([L(1.5, -1.35, 0.52), L(1.1, -1.37, 0.52), L(0.72, -1.35, 0.52)], 0.07, w[0], seg=12, steps=5, lump=0.0)
    for x in (0.78, 1.0):
        sausage([L(x, -1.37, 0.52), L(x, -1.48, 0.52), L(x, -1.60, 0.52)], 0.06, w[0], (0.1, 1, 0), 12, 4, 0.0)
    off = text("OFFLINE", L(0.98, 0.84, 0.52), 0.46, hand("alarm", (206, 118, 78)), LEFT, 0.02)
    on = text("ONLINE", L(0.98, 0.84, 0.52), 0.46, hand("lime", (136, 170, 98)), LEFT, 0.02)
    return off, on


def wires():
    w = [hand("wire%d" % i, q) for i, q in enumerate(WIRES)]
    lump = hand("joint", STONE)
    def run(points, i):
        """x, y, сдвиг соседнего провода по x и по y: на поворотах они идут рядом и не путаются."""
        sausage([on_wall(x + dx * i, y + dy * i, 0.28) for x, y, dx, dy in points], 0.125, w[i], seg=16, steps=8, lump=0.03)
    for i in range(4):
        run([(395, 340, 27, 0), (405, 230, 26, 6), (500, 140, 14, 22), (640, 118, 0, 27), (900, 132, 0, 27), (1180, 118, 0, 27), (1345, 150, 0, 27)], i)
        run([(1360, 150, 0, 27), (1560, 128, 0, 27), (1760, 138, 0, 27), (1930, 150, -14, 24), (1998, 230, -26, 10), (2006, 380, -27, 0), (2000, 540, -27, 0)], i)
        run([(1925, 540, 27, 0), (1922, 700, 27, 0), (1930, 860, 27, 0), (1925, 1010, 27, 0)], i)
        run([(2000, 505, 0, 24), (2075, 470, 14, 20), (2110, 330, 27, 0), (2150, 190, 20, 14), (2280, 130, 0, 27), (2700, 150, 0, 27), (2980, 128, 0, 27), (3100, 145, -8, 27), (3195, 215, -24, 18), (3205, 450, -27, 0), (3190, 640, -27, 0), (3180, 760, -27, 0)], i)
    brick(on_wall(1392, 190, 0.35), (1.25, 0.8, 1.45), lump, rot(y=4), 0.35)
    brick(on_wall(1965, 540, 0.35), (1.45, 0.8, 1.15), lump, rot(y=-5), 0.35)
    for px, py in ((1392, 190), (1965, 540)):
        for s in (-1, 1):
            c = on_wall(px, py, 0.80)
            ball("rivet", c + Vector((0.36 * s, 0, 0.34 * s)), 0.13, hand("knob", MUSTARD), None, (1, 0.6, 1), 0.02)


def door():
    y = BACK - 0.45
    w, dark = hand("doorframe", BARK, 0.9, 0.75, "z"), timber(True, (116, 80, 64), "leaf")
    foot = at(0, 1012, y).z
    top = at(0, 405, y).z
    for px, lean in ((1466, -1.2), (1832, 1.0)):
        brick((at(px, 0, y).x, y, (foot + top) / 2), (0.60, 1.0, top - foot + 0.2), w, rot(y=lean * 0.6), 0.08)
    brick((at(1650, 0, y).x, y - 0.1, top + 0.12), (4.45, 1.1, 0.64), hand("lintel", BARK, 0.9, 0.75, "x"), rot(y=0.8), 0.10)
    a, b = at(1468, 0, y).x, at(1830, 0, y).x
    n = 12
    grid = [(a + (b - a) * i / n, y + 0.22, foot + (top - foot) * j / n) for i in range(n + 1) for j in range(n + 1)]
    hole = mesh("hole", grid, [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)], void(), None)
    old = set(bpy.data.objects)
    y += 0.05
    c = Vector((at(1648, 0, y).x, y, (foot + top) / 2 - 0.12))
    h = top - foot - 0.50
    for k, x in enumerate((-1.08, 0.0, 1.08)):  # три кривые доски
        brick(c + Vector((x, 0, 0)), (1.12, 0.40, h + 0.22 - 0.10 * (k % 2)), dark, rot(y=(0.8, -0.5, 0.6)[k]), 0.35)
    for z in (h / 2 - 0.62, -h / 2 + 0.75):
        brick(c + Vector((0, -0.24, z)), (3.05, 0.28, 0.62), hand("rail", (112, 76, 60), 0.9, 0.75, "x"), rot(y=1.5 if z > 0 else -1.5), 0.35)
        for s in (-1, 1):
            ball("nail", c + Vector((1.12 * s, -0.42, z)), 0.12, hand("knob", MUSTARD), None, (1, 0.6, 1), 0.02)
    cream = hand("cream", CREAM)
    text("OFFICE", c + Vector((0.05, -0.28, 0.98)), 0.66, cream, rot(y=-2), 0.03)
    text("LOBBY", c + Vector((0.05, -0.28, 0.32)), 0.66, cream, rot(y=2), 0.03)
    ball("handle", c + Vector((-1.12, -0.50, -0.42)), 0.27, hand("knob", MUSTARD), None, (1, 0.9, 1), 0.04)
    brick(c + Vector((0.12, -0.24, -0.72)), (1.35, 0.16, 0.42), hand("knob", MUSTARD), rot(y=-3), 0.4)  # щель для писем
    brick(c + Vector((0.12, -0.36, -0.72)), (1.0, 0.12, 0.13), hand("ink", INK), rot(y=-3), 0.4)
    return set(bpy.data.objects) - old, hole


def glow(center):
    """Свет за дверью: в середине ярче, к краям гаснет."""
    m = void("white", (255, 255, 255))
    n, l = m.node_tree.nodes, m.node_tree.links
    co, off, far, k = (n.new("ShaderNode" + t) for t in ("TexCoord", "VectorMath", "VectorMath", "MapRange"))
    off.operation, off.inputs[1].default_value, far.operation = "SUBTRACT", center, "LENGTH"
    k.interpolation_type = "SMOOTHSTEP"
    for name, v in (("From Min", 0.3), ("From Max", 4.2), ("To Min", 1.0), ("To Max", 0.35)):
        k.inputs[name].default_value = v
    l.new(co.outputs["Object"], off.inputs[0])
    l.new(off.outputs[0], far.inputs[0])
    l.new(far.outputs["Value"], k.inputs["Value"])
    l.new(k.outputs[0], next(x for x in n if x.type == "EMISSION").inputs["Strength"])
    return m


def sign(s, px, py, size, tilt):
    c = on_wall(px, py, 0.25)
    brick(c, size, hand("sign", STONE), rot(y=tilt), 0.35)
    text(s, c + Vector((0, -0.24, 0)), 0.46, hand("ink", INK), rot(y=tilt), 0.03)


def tunnel():
    y = BACK - 0.5
    cx, r = 2434, 1.30
    foot, spring = at(0, 1012, y).z, at(0, 610, y).z
    c = at(cx, 0, y)
    pts = [(c.x - r, foot + (spring - foot) * t) for t in (0, 0.3, 0.6)] + [(c.x - r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, math.pi, 25)] + [(c.x + r, foot + (spring - foot) * t) for t in (0.6, 0.3, 0)]
    mesh("hole", [(x, y + 0.1, z) for x, z in pts], [tuple(range(len(pts)))], void(), None)
    stone = [hand("arch%d" % i, q) for i, q in enumerate([STONE, (184, 154, 118), (146, 118, 100)])]
    for i in range(8):  # валуны вместо ровной арки
        a = math.pi * (i + 0.5) / 8
        q = r + 0.40
        brick((c.x - q * math.cos(a), y - 0.2, spring + q * math.sin(a)), (0.88, 1.1, 0.72), stone[i % 3], rot(y=math.degrees(a)), 0.4)
    side = spring - foot
    for s in (-1, 1):
        for j in range(4):
            brick((c.x + s * (r + 0.42 + 0.05 * (j % 2)), y - 0.2, foot + side * (j + 0.5) / 4), (0.98 - 0.12 * (j % 2), 1.1, side / 4 - 0.03), stone[(j + s) % 3], rot(y=s * (j % 3 - 1) * 2), 0.4)
    leaf = timber(True, (104, 70, 56), "hatchleaf")  # створка распахнута внутрь
    brick((c.x + 0.98, y - 0.02, foot + 1.95), (0.60, 0.22, 3.8), leaf, rot(y=1), 0.3)
    ball("handle", (c.x + 0.80, y - 0.24, foot + 2.0), 0.15, hand("knob", MUSTARD), None, lump=0.02)


def cactus():
    g = hand("cactus", (82, 130, 82))
    c = at(2105, 1052, 1.3)
    c.z = FLOOR
    pot(c, 0.72, 1.25)
    k = c + Vector((0, 0, 1.1))
    parts = [([(0, 0, 0), (0.06, 0, 1.1), (-0.04, 0, 2.15)], (0.40, 0.46, 0.36)),
             ([(0.2, -0.05, 0.9), (0.78, -0.1, 0.85), (0.84, -0.1, 1.55)], (0.2, 0.25, 0.22)),
             ([(-0.2, -0.05, 0.55), (-0.76, -0.1, 0.55), (-0.82, -0.1, 1.15)], (0.2, 0.25, 0.22))]
    rng = np.random.default_rng(2)
    spine = hand("spine", (232, 214, 176), 0.9)
    for pts, rad in parts:
        pts = [k + Vector(p) for p in pts]
        limb("cactus", pts, rad, rad, (0, 1, 0.02), g, None, 24, 8, 0.05, pts[0].x)
        path = smooth_path(pts, 6)[1:]
        for i, p in enumerate(path):
            for _ in range(2):
                a = rng.uniform(-1.3, 1.3)
                d = Vector((math.sin(a), -math.cos(a), rng.uniform(-0.2, 0.5))).normalized()
                q = p + d * float(np.interp(i / len(path), (0, 0.5, 1), rad))
                rod(q - d * 0.05, q + d * 0.13, 0.026, spine)
    for i in range(5):  # цветок набекрень
        a = math.tau * i / 5
        ball("petal", k + Vector((-0.10 + 0.17 * math.cos(a), -0.12, 2.56 + 0.15 * math.sin(a))), 0.13, hand("petal", (196, 118, 112)), None, (1, 0.6, 1), 0.02)
    ball("heart", k + Vector((-0.10, -0.22, 2.56)), 0.10, hand("knob", MUSTARD), None, lump=0.01)


def pot(c, r, h, soil=None):
    t = hand("terra", (188, 140, 108))
    lathe(c, [(r * 0.72, 0), (r * 0.80, 0.08), (r * 0.98, h * 0.72), (r * 1.14, h * 0.76), (r * 1.18, h * 0.98), (r * 1.0, h), (r * 0.9, h * 0.9), (0.1, h * 0.88)], t)
    ball("soil", c + Vector((0, 0, h * 0.90)), r * 0.95, soil or hand("soil", (74, 48, 38)), None, (1, 1, 0.22), 0.06)


def bush(px, py, y, seed, soil=None):
    """Щучий хвост: толстые скрученные листья."""
    c = at(px, py, y)
    c.z = FLOOR
    pot(c, 1.0, 1.55, soil)
    rng = np.random.default_rng(seed)
    tones = [hand("leaf%d" % i, q, 0.5) for i, q in enumerate([(80, 110, 76), (100, 128, 82), (72, 100, 78)])]
    for i in range(8):
        a = math.tau * i / 8 + rng.uniform(-0.2, 0.2)
        h, out = rng.uniform(1.7, 2.6), rng.uniform(0.5, 1.15)
        b = c + Vector((0.42 * math.cos(a), 0.42 * math.sin(a), 1.35))
        d = Vector((math.cos(a), math.sin(a) * 0.5, 0))
        limb("leaf", [b, b + d * out * 0.35 + Vector((0.08, 0, h * 0.45)), b + d * out * 0.7 + Vector((-0.06, 0, h * 0.8)), b + d * out * 1.15 + Vector((0, 0, h))], [0.20, 0.30, 0.22, 0.05], [0.09, 0.10, 0.08, 0.04], (0.15 * math.cos(i), 1, 0.05), tones[i % 3], None, 18, 8, 0.05, i)


def desk():
    old = set(bpy.data.objects)
    y = -0.35
    x = at(838, 0, y).x
    w = timber(True, (134, 98, 74), "deskwood")
    brick((x, y, FLOOR + 1.24), (2.75, 1.5, 2.92), w, rot(y=-1.5, z=5), 0.10)
    top = FLOOR + 2.86
    brick((x + 0.02, y, top), (3.65, 2.1, 0.42), timber(False, (144, 106, 80), "desktop"), rot(y=1.5, z=5), 0.4)
    brick((x, y - 0.80, FLOOR + 1.75), (1.9, 0.16, 0.85), timber(False, (122, 86, 66), "drawer"), rot(y=-3, z=5), 0.35)
    ball("knob", (x + 0.05, y - 0.98, FLOOR + 1.75), 0.15, hand("knob", MUSTARD), None, lump=0.02)
    al = hand("alu", (150, 138, 130))
    brick((x - 0.05, y - 0.05, top + 0.27), (2.0, 1.3, 0.16), al, rot(y=1), 0.4)
    R = rot(x=14, y=-2)
    c = Vector((x + 0.02, y - 0.45, top + 0.95))
    brick(c, (2.0, 0.18, 1.28), al, R, 0.4)
    ball("logo", c + R @ Vector((0, -0.12, 0)), 0.20, hand("logo", (206, 200, 186), 0.85), None, (1, 0.35, 1.1), 0.02)
    return set(bpy.data.objects) - old


def terminal():
    y = 0.75
    c = at(3140, 1055, y)
    c.z = FLOOR
    w = timber(True, (122, 86, 66), "stool")
    for s in (-1, 1):
        for d in (-0.45, 0.5):
            limb("leg", [c + Vector((s * 1.22, d, 0.05)), c + Vector((s * 1.12, d, 0.8)), c + Vector((s * 1.02, d, 1.5))], [0.2, 0.22, 0.2], [0.2] * 3, (0, 1, 0.02), w, None, 16, 6, 0.05, s)
    brick(c + Vector((0, 0, 1.62)), (3.3, 1.9, 0.44), timber(False, (136, 98, 74), "stooltop"), rot(y=-1.5), 0.4)
    beige = hand("beige", (206, 186, 164))
    brick(c + Vector((0, 0, 2.12)), (2.25, 1.6, 0.56), beige, rot(y=1), 0.4)
    m = c + Vector((0, 0, 3.35))
    R = rot(y=-3)
    brick(m, (2.4, 1.7, 1.95), beige, R, 0.4)
    brick(m + R @ Vector((0, -0.90, 0.08)), (1.86, 0.32, 1.38), hand("crtglass", (44, 46, 42), rough=0.4), R, 0.4)
    lime = hand("lime", (136, 170, 98))
    for j, (x, k) in enumerate(((-0.38, 0.7), (-0.18, 1.1), (-0.50, 0.45))):
        brick(m + R @ Vector((x, -1.10, 0.42 - j * 0.30)), (k, 0.08, 0.12), lime, R, 0.5)
    for i, q in enumerate((lime, hand("alarm", (206, 118, 78)))):
        ball("lamp", c + Vector((0.65 + i * 0.32, -0.86, 2.12)), 0.11, q, None, (1, 0.6, 1), 0.01)


def directory():
    c = on_wall(3428, 580, 0.25)
    L = lambda x, z: c + RIGHT @ Vector((x, -0.26, z))
    brick(c, (2.5, 0.40, 4.1), hand("paper", CREAM), RIGHT, 0.3)
    ink = hand("ink", INK)
    text("MAP", L(0, 1.45), 0.62, ink, RIGHT, 0.03)
    tones = [hand("teal", TEAL), hand("alarm", (206, 118, 78)), hand("sign", STONE), hand("knob", MUSTARD)]
    for x, z, a, b, k in ((-0.55, 0.65, 0.75, 0.6, 2), (0.45, 0.55, 0.8, 0.8, 0), (-0.5, -0.35, 0.8, 0.8, 0), (0.5, -0.55, 0.65, 0.65, 1), (-0.45, -1.35, 0.9, 0.6, 3), (0.55, -1.4, 0.6, 0.55, 2)):
        brick(L(x, z), (a, 0.18, b), tones[k], RIGHT @ rot(y=x * 8), 0.4)
    sausage([L(-0.1, 0.62), L(-0.02, 0.1), L(-0.05, -0.5), L(0.05, -1.35)], 0.06, ink, seg=12, steps=5, lump=0.0)


def room():
    start_objects = [miniature(props.shelf, on_wall(1022, 500, 0.62), 0.262, rot(y=1.2)), miniature(props.cabinet, on_wall(2885, 640, 0.75), 0.212, rot(y=-1.5))]
    set_scene()
    lamp(2434, 300, -5, 2.0, 200, (1.0, 0.76, 0.44), at(2500, 900, 1))
    shell()
    planks()
    rug()
    off, on = board()
    wires()
    leaf, hole = door()
    sign("MAIN ENTRANCE", 1650, 294, (4.3, 0.36, 0.72), 1.5)
    sign("SERVICE TUNNEL", 2434, 322, (4.5, 0.36, 0.80), -2)
    tunnel()
    cactus()
    bush(140, 1150, -1.7, 4)
    bush(3425, 1150, -1.7, 9, hand("goo", GOO))
    terminal()
    directory()
    table = desk()
    warp_all()
    for o in set(off) | set(on) | leaf:
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        o.visible_camera = False
    for o in table:
        o.visible_camera = False
    if sys.argv[-1] == "room":
        layer("lobby.jpg")
    layer("lobby/desk.png", DESK, table, True)
    layer("lobby/door.png", LEAF, leaf, True)
    layer("lobby/offline.png", STATUS, set(off), True)
    layer("lobby/online.png", STATUS, set(on), True)
    hole.data.materials.clear()
    hole.data.materials.append(glow(at(1648, 800, BACK)))
    layer("lobby/doorhole.png", LEAF, {hole}, True)
    for name, px, py, off_ in (("HINT0", 420, 525, 0.9), ("HINT3", 588, 525, 0.9), ("TERMINAL", 3135, 740, 3), ("SHELF", 1022, 500, 0.6), ("CABINET", 2885, 640, 0.6), ("LAPTOP", 838, 740, 3.8)):
        print("SPOT", name, pixel(warp(on_wall(px, py, off_))))


if __name__ == "__main__":
    start()
    os.makedirs(os.path.join(ROOT, "assets", "lobby"), exist_ok=True)
    room()

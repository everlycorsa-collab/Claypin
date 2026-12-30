"""Серверная: подвал с трубами, толстыми стойками, вентилятором и щитком.

blender -b --factory-startup -P art/server_room.py -- room|parts
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rooms
from rooms import *

leds = []


def pipe(points, r, m, y=2.4, joints=()):
    pts = [at(px, py, y) for px, py in points]
    limb("pipe", pts, [r] * len(pts), [r] * len(pts), (0, 1, 0.02), m, None, 24, 8, 0.03, points[0][0])
    for px, py, horizontal in joints:
        c = at(px, py, y)
        size = (0.48, r * 2.9, r * 2.9) if horizontal else (r * 2.9, r * 2.9, 0.48)
        brick(c, size, m, power=0.35)


def cable(points, r, m):
    pts = [Vector(p) for p in points]
    limb("cable", pts, [r] * len(pts), [r] * len(pts), (0.1, 1, 0.2), m, None, 16, 7, 0.02, 1)


def masonry():
    """Стена местами отвалилась до кирпича. Столбы и балка кривые."""
    plaster_wall()
    tones = [hand("brick%d" % i, c) for i, c in enumerate([BRICK, (156, 100, 76), (184, 124, 94)])]
    rng = np.random.default_rng(5)
    for cx, cz, rx, rz in ((-10.4, 1.3, 2.3, 1.9), (3.3, -2.8, 2.8, 1.6), (13.4, 1.0, 2.8, 2.1), (-15.6, 3.4, 2.2, 1.4)):
        for row in range(-3, 4):
            for col in range(-3, 4):
                x, z = cx + (col + (0.5 if row % 2 else 0)) * 1.62, cz + row * 0.92
                if ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 < 1.0 + rng.uniform(-0.25, 0.2):
                    brick((x, BACK - 0.05, z), (1.5 + rng.uniform(-0.15, 0.05), 0.7, 0.80), tones[rng.integers(3)], rot(y=rng.uniform(-2.5, 2.5)), 0.4)
    for px, lean in ((-60, 1), (840, -0.7), (3262, 0.7)):
        brick((at(px, 0, BACK - 0.35).x, BACK - 0.35, 0.8), (0.72, 0.9, 11.8), timber(True), rot(y=lean * 0.7), 0.04)
    brick((0, BACK - 0.45, 5.75), (44, 1.0, 1.0), timber(), power=0.2)
    brick((0, BACK - 0.35, FLOOR + 0.28), (44, 0.5, 0.62), timber(), power=0.25)


def rack(px0, px1, top, body, units, lean=0.0, taper=0.0, bow=0.0):
    """Стойка как толстый шкаф: сверху шире или уже, пузатая, с крупными блоками."""
    y = 1.4
    old = set(bpy.data.objects)
    a, b = at(px0, 1000, y - 0.9), at(px1, 1000, y - 0.9)
    w, h = b.x - a.x, at(0, top, y - 0.9).z - FLOOR
    base = Vector(((a.x + b.x) / 2, y, FLOOR))
    P = lambda x, d, z: base + Vector((x, d, z))

    def shape(p):
        t = max(0.0, (p[2] - FLOOR) / h)
        x = (p[0] - base.x) * (1 + taper * (t - 0.4)) + bow * math.sin(math.pi * min(t, 1)) + math.tan(math.radians(lean)) * t * h
        return Vector((base.x + x, p[1], p[2]))

    dark, brass = hand("rackdark", (50, 40, 42)), hand("knob", MUSTARD)
    brick(P(0, 0.1, h / 2 + 0.1), (w, 1.9, h - 0.2), body, power=0.2)
    brick(P(0, -0.88, h / 2 + 0.1), (w - 0.62, 0.36, h - 0.95), dark, power=0.2)
    fronts = [hand("u%d" % i, c) for i, c in enumerate([(136, 122, 112), (116, 106, 102), (150, 132, 116)])]
    room, z = h - 1.35, 0.78
    for i, share in enumerate(units):
        t = room * share / sum(units)
        brick(P(0, -1.04, z + t / 2), (w - 0.84, 0.36, t - 0.14), fronts[i % 3], rot(y=(-0.6, 0.5, 0.2)[i % 3]), 0.35)
        for k in range(3 if w > 3.1 else 2):  # дырки пальцем
            ball("hole", P(-w * 0.02 + k * 0.26 - 0.1, -1.23, z + t / 2), 0.09, dark, None, (1, 0.4, min(2.4, t * 1.6)), 0.01)
        for k in range(2):
            ball("socket", P(-w / 2 + 0.72 + k * 0.32, -1.23, z + t / 2), 0.12, dark, None, (1, 0.4, 1), 0.01)
            leds.append(shape(P(-w / 2 + 0.72 + k * 0.32, -1.28, z + t / 2)))
        ball("knob", P(w / 2 - 0.80, -1.28, z + t / 2), 0.19, brass, None, (1, 0.8, 1), 0.03)
        z += t
    for s in (-1, 1):
        ball("foot", P(s * (w / 2 - 0.4), -0.3, 0.12), 0.34, dark, None, (1, 1.4, 0.7), 0.04)
    bend(set(bpy.data.objects) - old, shape)


def hatch():
    cx = 430
    stone = hand("stone", STONE)
    y = BACK - 0.75
    foot = FLOOR
    c = at(cx, 1000, y)
    k = (FAR + y) / FAR
    r = 1.22 * k
    spring = foot + 1.75
    pts = [(c.x - r, foot)] + [(c.x - r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, math.pi, 21)] + [(c.x + r, foot)]
    mesh("hole", [(x, y - 0.12, z) for x, z in pts], [tuple(range(len(pts)))], void(), None)
    for i in range(7):  # арка из камней
        a = math.pi * (i + 0.5) / 7
        brick((c.x - (r + 0.33) * math.cos(a), y - 0.15, spring + (r + 0.33) * math.sin(a)), (0.74, 0.9, 0.74), stone, rot(y=math.degrees(a)), 0.2)
    for s in (-1, 1):
        for j in range(2):
            brick((c.x + s * (r + 0.35 + 0.06 * j), y - 0.15, foot + 0.44 + j * 0.86), (0.84 - 0.1 * j, 0.9, 0.84), stone, power=0.3)
    p = at(cx, 560, BACK - 0.75)
    brick(p, (3.3, 0.22, 1.15), timber(False, (138, 100, 76), "sign"), rot(y=-3), 0.1)
    ink = hand("cream", CREAM)
    text("BACKDOOR", p + Vector((0, -0.16, 0.17)), 0.46, ink, rot(y=-3), 0.02)
    text("(shhh...)", p + Vector((0, -0.16, -0.27)), 0.32, ink, rot(y=-3), 0.015)


def fusebox():
    y = BACK - 0.9
    c = at(2590, 700, y)
    box_m, dark = hand("fbox", TEAL), hand("fdark", INK)
    brick(c, (3.5, 1.1, 4.6), box_m, power=0.10)
    brick(c + Vector((0, -0.58, 0)), (3.0, 0.16, 4.1), hand("fdoor", MUSTARD), power=0.09)
    brick(c + Vector((1.15, -0.74, 0.1)), (0.34, 0.34, 0.95), dark, power=0.4)
    # молния
    z = [(0.1, 1.25), (-0.55, 0.1), (-0.05, 0.1), (-0.3, -0.95), (0.55, 0.45), (0.05, 0.45), (0.45, 1.25)]
    n = len(z)
    f, b = [c + Vector((x - 0.1, -0.80, q)) for x, q in z], [c + Vector((x - 0.1, -0.60, q)) for x, q in z]
    mesh("bolt", f + b, [tuple(range(n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], hand("bolt", (178, 86, 62)), None)
    text("DANGER", c + Vector((0, -0.70, -1.45)), 0.46, dark, depth=0.02)
    for i, col in enumerate(WIRES):
        x = 2470 + i * 78
        pts = [at(x + 40 * math.sin(i * 2), -60, y), at(x - 26 + 18 * i, 160, y - 0.1), at(x + 14, 330, y), at(x, 475, y)]
        limb("wire", pts, [0.19] * 4, [0.19] * 4, (0, 1, 0), hand("wire%d" % i, col), None, 18, 8, 0.02, i)
        brick(at(x, 470, y), (0.52, 0.6, 0.42), dark, power=0.3)


def bucket():
    c = at(3010, 1040, 0.9)
    c.z = FLOOR
    tin = hand("tin", (140, 132, 126))
    lathe(c, [(0.85, 0), (0.92, 0.1), (1.12, 1.5), (1.24, 1.62), (1.18, 1.72), (1.02, 1.66), (0.2, 1.55)], tin)
    goo = hand("goo", GOO)
    ball("goo", c + Vector((0, 0, 1.62)), 1.0, goo, None, (1, 1, 0.5), 0.12)
    ball("goo", c + Vector((-0.35, -0.2, 2.0)), 0.5, goo, None, (1, 1, 0.7), 0.08)
    limb("spill", [c + Vector((0.7, -0.75, 1.7)), c + Vector((0.8, -0.98, 1.3)), c + Vector((0.76, -0.95, 0.75))], [0.2, 0.17, 0.2], [0.14] * 3, (0, 1, 0), goo, None, 16, 6, 0.03)
    ball("puddle", c + Vector((0.9, -0.9, 0.0)), 0.8, goo, None, (1.3, 0.8, 0.12), 0.05)
    brass = hand("copper", BRICK)
    pipe([(3640, 470), (3300, 470), (3090, 474), (3016, 520), (3010, 640)], 0.36, brass, 1.0, [(3200, 470, True), (3010, 636, False)])
    ball("drip", at(3010, 662, 1.0), 0.28, goo, None, (1, 1, 1.1), 0.03)


def junk():
    beige, dark = hand("beige", CREAM), hand("crtglass", (48, 44, 44), rough=0.4)
    def crt(px, z, y, s, R):
        c = Vector((at(px, 0, y).x, y, z))
        brick(c, (2.6 * s, 1.8, 2.1 * s), beige, R, 0.16)
        brick(c + R @ Vector((0, -1.0, 0.08)), (2.1 * s, 0.30, 1.55 * s), dark, R, 0.18)
        return c, R
    crt(3385, FLOOR + 1.12, 1.6, 1.05, rot(z=-7))
    crt(3330, FLOOR + 3.18, 1.7, 0.92, rot(z=10, y=4))
    c, R = crt(3480, FLOOR + 0.85, -0.6, 0.8, rot(z=-16, y=-3))
    for s in (-0.35, 0.35):  # крестики вместо глаз
        for t in (45, -45):
            Q = R @ rot(y=t)
            brick(c + R @ Vector((s, -1.20, 0.18)), (0.46, 0.10, 0.13), hand("deadgreen", (136, 170, 98)), Q, 0.3)
    brick(c + R @ Vector((0, -1.20, -0.25)), (0.66, 0.10, 0.12), hand("deadgreen", (136, 170, 98)), R, 0.3)


def slate():
    """Грифельная доска, на которую игра лепит порядок проводов."""
    y = BACK - 0.7
    c = at(2160, 640, y)
    brick(c, (3.4, 0.28, 1.9), timber(), rot(y=2), 0.1)
    brick(c + Vector((0, -0.14, 0)), (2.95, 0.14, 1.45), hand("slate", (56, 50, 50)), rot(y=2), 0.08)
    text("WIRES", c + Vector((-0.1, -0.24, 0.42)), 0.42, hand("chalk", (226, 212, 184), 0.9), rot(y=2), 0.015)
    for s in (-1, 1):
        cable([c + Vector((s * 1.3, 0, 0.9)), c + Vector((s * 0.7, 0.1, 1.5)), c + Vector((0, 0.1, 1.95))], 0.05, hand("rope", (166, 132, 86)))
    ball("nail", c + Vector((0, 0, 1.97)), 0.09, hand("fdark", INK), None, lump=0)


def fan_hole():
    y = BACK - 0.55
    c = at(2160, 270, y)
    rim = hand("rim", MUSTARD)
    ball("dark", c + Vector((0, -0.02, 0)), 1.75, void(), None, (1, 0.04, 1), 0)
    pts = [c + Vector((1.78 * math.cos(a), -0.1, 1.78 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 17)]
    limb("ring", pts, [0.30] * 17, [0.30] * 17, (0, 1, 0), rim, None, 20, 6, 0.03)


def ceiling_pipes():
    copper, green, gray = hand("copper", BRICK), hand("pteal", TEAL), hand("pgray", STONE)
    pipe([(-80, 62), (900, 58), (1900, 66), (2900, 56), (3660, 62)], 0.48, gray, 2.0, [(520, 60, True), (1500, 63, True), (2380, 62, True), (3250, 58, True)])
    pipe([(-80, 158), (500, 160), (690, 166), (742, 220), (746, 600), (746, 1010)], 0.34, copper, 2.1, [(300, 160, True), (746, 420, False), (746, 940, False)])
    pipe([(3660, 176), (3300, 172), (2950, 168), (2900, 120), (2896, -40)], 0.32, green, 2.2, [(3120, 170, True)])
    # вентиль
    c = at(746, 690, 1.5)
    red = hand("valve", MUSTARD)
    pts = [c + Vector((0.86 * math.cos(a), -0.25, 0.86 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 13)]
    limb("wheel", pts, [0.17] * 13, [0.17] * 13, (0, 1, 0), red, None, 16, 6, 0.015)
    for a in (0, 60, 120):
        d = rot(y=a) @ Vector((0.84, 0, 0))
        rod(c + d + Vector((0, -0.25, 0)), c - d + Vector((0, -0.25, 0)), 0.10, red)


def room():
    set_scene()
    lamp(2590, 300, -6, 2.5, 420, (1.0, 0.72, 0.36), at(2590, 760, 2))  # щиток в тёплом пятне
    masonry()
    planks()
    ceiling_pipes()
    hatch()
    rack(900, 1220, 300, hand("rcream", CREAM), (1.2, 1, 1.4, 1, 1.2), -0.5, 0.04, -0.03)
    rack(1275, 1600, 190, hand("rteal", TEAL), (1.4, 1, 1, 1.5, 1, 1.2), 0.3, -0.05, 0.03)
    rack(1645, 1945, 440, hand("rrust", BRICK), (1.3, 1, 1.2, 1), 2.0, 0.05, 0.0)
    sag = [hand("wire%d" % i, c) for i, c in enumerate(WIRES)]
    for i in range(4):  # спагетти между стойками и щитком
        y = 0.9 - i * 0.06
        cable([at(985 + i * 46, 330, 1.4), at(1010 + i * 50, 215 - i * 16, 1.2), at(1160 + i * 40, 150 + i * 12, 1.4), at(1330 + i * 34, 215, 1.4)], 0.12, sag[i])
        cable([at(1480 + i * 34, 215, 1.4), at(1610 + i * 28, 130 + i * 20, 1.2), at(1750 + i * 22, 300 + i * 24, 1.1), at(1800 + i * 32, 460, 1.4)], 0.12, sag[(i + 1) % 4])
        cable([Vector((at(1575 - i * 36, 0, 0.3).x, 0.35, FLOOR + 0.6)), Vector((at(1640, 0, 0).x, -0.2 - i * 0.36, FLOOR + 0.12)), Vector((at(1900 + i * 20, 0, 0).x, -0.9 - i * 0.40, FLOOR + 0.10)), Vector((at(2250, 0, 0).x, 0.1 - i * 0.46, FLOOR + 0.10)), Vector((at(2480 + i * 50, 0, 0).x, 1.3, FLOOR + 0.1)), at(2490 + i * 62, 930, 2.3)], 0.12, sag[(i + 2) % 4])
    fan_hole()
    slate()
    fusebox()
    bucket()
    junk()
    warp_all()
    layer("server_room.jpg")
    for name, px, py, y in (("FAN", 2160, 270, BACK - 0.6), ("SLATE", 2160, 640, BACK - 0.9), ("DRIP", 3010, 690, 1.0), ("BUCKET", 3010, 870, 0.9), ("BOX", 2590, 700, BACK - 1.4), ("RACK", 1960, 820, 0.4), ("HATCH", 430, 1000, BACK - 0.7)):
        print("SPOT", name, pixel(warp(at(px, py, y))))
    with open(os.path.join(ROOT, "scripts", "server_leds.gd"), "w", encoding="utf8", newline="\n") as f:
        f.write("class_name ServerLeds\n## Где на фоне серверной лампочки. Файл пишет art/server_room.py.\n\nconst AT: Array[Vector2] = [%s]\n" % ", ".join("Vector2(%d, %d)" % pixel(warp(p)) for p in leds))


def parts():
    """Вентилятор и зелёный сосед, который выглядывает из-за стойки."""
    props.OUT = os.path.join(ROOT, "assets", "closeups")
    stage(320, 320, True, 0.6)
    tin = hand("tinfan", (150, 136, 120))
    for i in range(4):
        R = rot(y=i * 90)
        limb("blade", [R @ Vector((0.15, 0, 0)), R @ Vector((0.75, -0.05, 0.12)), R @ Vector((1.36, 0, 0.05))], [0.18, 0.46, 0.40], [0.07] * 3, (0, 1, 0.25), tin, None, 20, 8, 0.02, i)
    ball("hub", (0, -0.12, 0), 0.30, hand("copper", BRICK), None, lump=0.02)
    shoot("fan", True)
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        bpy.data.objects.remove(o, do_unlink=True)
    g = hand("gob", (98, 146, 84))
    ball("body", (0, 0, -0.45), 0.95, g, None, (0.85, 0.7, 1.15), 0.06)
    for s in (-1, 1):
        limb("ear", [(0.32 * s, 0, 0.45), (0.5 * s, 0, 0.95), (0.62 * s, 0, 1.4)], [0.2, 0.15, 0.07], [0.14, 0.1, 0.06], (0, 1, 0), g, None, 16, 6, 0.02)
        ball("eye", (0.27 * s, -0.62, 0.12), 0.25, hand("eye", (236, 220, 184), 0.9), None, lump=0.01)
        ball("pupil", (0.27 * s + 0.07, -0.86, 0.1), 0.09, hand("ink", (40, 30, 28)), None, lump=0)
    limb("mouth", [(-0.22, -0.7, -0.38), (0.02, -0.76, -0.47), (0.28, -0.7, -0.36)], [0.04] * 3, [0.05] * 3, (0, 1, 0), hand("ink", (40, 30, 28)), None, 12, 6, 0)
    shoot("neighbour", True)


if __name__ == "__main__":
    start()
    globals()[sys.argv[sys.argv.index("--") + 1]]()

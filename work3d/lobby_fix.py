"""Чёткие вывеска, проём тоннеля и шкафчик поверх фона лобби.

blender -b --factory-startup -P art/lobby_fix.py
Исходник assets/source не меняется, результат пишется в godot/assets/lobby.jpg.
"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props
from props import *

W, H = 3576, 1184
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "assets", "source", "office_lobby_bg_level_1_mvp.png")
BOX = (2180, 240, 3300, 1050)  # что рендерим, пиксели фона


def at(px, py, y=0.0):
    return Vector(((px - W / 2) / 100, y, (H / 2 - py) / 100))


def sign():
    board = mat("signboard", (166, 142, 120), 0.85)
    brick(at(2428, 322, -0.05), (3.86, 0.30, 0.86), board, power=0.10)
    text("SERVICE TUNNEL", at(2428, 324, -0.24), 0.43, mat("signink", (92, 60, 46), 0.85), depth=0.012, bevel=0.004)


def arch():
    w, dark = wood("archwood", (112, 76, 60), (3.0, 1.2, 0.35)), void()
    cx, r, spring = 2434, 1.22, at(0, 560).z
    foot = at(0, 1020).z
    c = at(cx, 0)
    # тёмная глубина
    pts = [(c.x - r, foot)] + [(c.x - r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, math.pi, 25)] + [(c.x + r, foot)]
    mesh("hole", [(x, 0.05, z) for x, z in pts], [tuple(range(len(pts)))], dark, None)
    brick((c.x - 0.3, 0.0, foot + 0.16), (1.9, 0.06, 0.36), mat("tfloor", (40, 26, 20), 0.6))
    # приоткрытая дверь
    door = wood("doorwood", (66, 44, 35), (3.0, 1.2, 0.35))
    x0, x1 = c.x + 0.55, c.x + 1.16
    vs = [(x0, 0.0, foot + 0.02), (x1, -0.05, foot - 0.02), (x1, -0.05, spring + 0.30), (x0 + 0.32, 0.0, spring + 0.84), (x0, 0.0, spring + 1.08)]
    n = len(vs)
    mesh("door", vs + [(x, 0.2, z) for x, _, z in vs], [tuple(range(n))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], door, None)
    for a, b in (((x0 + 0.14, foot + 0.35), (x0 + 0.14, foot + 2.1)), ((x0 + 0.50, foot + 0.30), (x0 + 0.50, foot + 2.1)), ((x0 + 0.14, foot + 2.1), (x0 + 0.50, foot + 2.1)), ((x0 + 0.14, foot + 0.35), (x0 + 0.50, foot + 0.30))):
        rod((a[0], -0.08, a[1]), (b[0], -0.08, b[1]), 0.035, door)
    brass = mat("brass", (142, 98, 48), 0.8, rough=0.4)
    limb("handle", [(x0 + 0.12, -0.1, foot + 3.15), (x0 - 0.10, -0.3, foot + 3.05), (x0 - 0.10, -0.3, foot + 2.62), (x0 + 0.12, -0.1, foot + 2.5)], [0.055] * 4, [0.055] * 4, (0, 1, 0), brass, None, 14, 6, 0.008)
    # рама одной колбаской
    m = r + 0.25
    path = [(c.x - m, -0.05, foot), (c.x - m, -0.05, (foot + spring) / 2)] + [(c.x - m * math.cos(a), -0.05, spring + m * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(c.x + m, -0.05, (foot + spring) / 2), (c.x + m, -0.05, foot)]
    k = len(path)
    ob = limb("frame", path, [0.25] * k, [0.25] * k, (0, 1, 0), w, None, 28, 9, 0.03, 3)
    for v in ob.data.vertices:  # ровный срез у пола
        v.co.z = max(v.co.z, foot - 0.03)


def cabinet_small():
    """Тот же шкафчик, что в крупном плане, уменьшенный до размера на фоне."""
    old = set(bpy.data.objects)
    keep = props.stage, props.shoot, props.wall
    props.stage = props.shoot = props.wall = lambda *a, **k: None
    props.cabinet()
    props.stage, props.shoot, props.wall = keep
    sx, sz, s = 3.44 / 17.4, 3.50 / 11.75, 0.235
    move = Matrix.Translation(at(2907, 643, -0.30))
    for o in set(bpy.data.objects) - old:
        if o.data.materials[0].name in ("wood", "wood_v", "back", "glass", "seam"):
            fit = Matrix.Diagonal((sx, 0.12, sz, 1))
        else:  # предметы уменьшаем без искажений, полку под ними сохраняем
            c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
            a = Vector((4.0 if c.x > 0 else -4.2, 0, 0.12 if c.z > 0 else -4.75))
            fit = Matrix.Translation((a.x * sx, 0, a.z * sz)) @ Matrix.Diagonal((s, 0.12, s, 1)) @ Matrix.Translation(-a)
        o.matrix_world = move @ fit


def merge(render):
    def load(path):
        im = bpy.data.images.load(path)
        im.colorspace_settings.name = "Non-Color"
        im.alpha_mode = "CHANNEL_PACKED"
        w, h = im.size
        px = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(px)
        return px.reshape(h, w, 4)[::-1].copy()
    bg, top = load(SRC), load(render)
    x0, y0, x1, y1 = BOX
    top = top[:y1 - y0, :x1 - x0]
    a = top[..., 3:]
    yy, xx = np.mgrid[y0:y0 + top.shape[0], x0:x0 + top.shape[1]]
    edge = np.minimum.reduce([xx - x0, x1 - 1 - xx, yy - y0, y1 - 1 - yy]) / 60.0
    a = a * np.clip(edge, 0, 1)[..., None]  # тени сходят на нет, шва не видно
    a = a * (1 - ((xx > 3024) & (yy > 658)))[..., None]  # монитор стоит перед шкафчиком
    part = bg[y0:y0 + top.shape[0], x0:x0 + top.shape[1]]
    part[..., :3] = part[..., :3] * (1 - a) + top[..., :3] * a
    im = bpy.data.images.new("out", W, H)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(bg[::-1].ravel())
    im.filepath_raw = os.path.join(ROOT, "godot", "assets", "lobby.jpg")
    im.file_format = "JPEG"
    im.save(quality=95)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    stage(W, H, True, 1.0)
    back = wall(0.12, plaster(), 0.02)
    back.is_shadow_catcher = True
    for v in back.data.vertices:  # ниже плинтуса уже пол, тень на него не кладём
        v.co.z = max(v.co.z, at(0, 1020).z)
    sign()
    arch()
    cabinet_small()
    r = bpy.context.scene.render
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = BOX[0] / W, BOX[2] / W
    r.border_min_y, r.border_max_y = 1 - BOX[3] / H, 1 - BOX[1] / H
    path = os.path.join(os.environ.get("TEMP", "/tmp"), "claypin_lobby_fix.png")
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    r.filepath = path
    bpy.ops.render.render(write_still=True)
    merge(path)

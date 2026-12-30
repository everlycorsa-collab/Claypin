"""Общее для комнат: гладкий пластилин, лёгкая кривизна, камера, свет, вывод слоёв.

Главный ориентир: The Neverhood. Крупные мягкие формы, тёплый свет и глубокие тени.
Камера поднята и сдвинута, поэтому плоскость y=0 ложится в кадр ровно 100 пикселей на единицу.
"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clay_kit, props
from props import *

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot")
W, H = 3576, 1184
FAR, UP = 50.0, 8.0
FLOOR = -4.88   # линия, по которой ходит Клейпин (1080 px)
BACK = 3.4      # стена
SATURATION, GAIN = 0.95, np.array([1.0, 1.0, 1.0], np.float32)

# палитра снята с первой картинки лобби
WALL, WOOD, BARK = (192, 156, 124), (104, 70, 54), (94, 62, 48)
BRICK, TEAL, MUSTARD, CREAM = (172, 112, 84), (104, 126, 120), (198, 156, 88), (204, 184, 156)
STONE, INK, GOO = (156, 134, 116), (66, 46, 38), (166, 118, 86)
WIRES = [(110, 134, 82), (150, 138, 128), (92, 114, 146), (188, 112, 72)]  # зелёный, серый, синий, рыжий
_hand = {}
TEXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
BEND = 0.07      # общая кривизна комнаты: 0 ровно, 1 волнами
LUMP = 0.18      # насколько мяты бруски
ZOOM = 1.0       # крупный план: во столько раз крупнее вмятины


# ---------- материал ----------

def hand(name, rgb, dark=0.9, rough=0.75, grain=None, dents=1.0, kind=None):
    """Матовый пластилин с фактурой первой картинки лобби. grain: "x" или "z", куда идут волокна дерева."""
    if name in _hand:
        return _hand[name]
    kind = kind or ("wood" if grain else "clay")
    m = bpy.data.materials.new("hand_" + name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value = rough
    p.inputs["Subsurface Weight"].default_value = 0.10
    p.inputs["Subsurface Radius"].default_value = (0.12, 0.07, 0.05)
    p.inputs["Specular IOR Level"].default_value = 0.16
    co = n.new("ShaderNodeTexCoord").outputs["Object"]
    im = bpy.data.images.load(os.path.join(TEXTURES, kind + ".png"), check_existing=True)
    im.colorspace_settings.name = "Non-Color"
    size = im.size[0] / 100.0 * ZOOM * {"wood": 0.8, "clay": 1.0, "plaster": 1.6}[kind]
    mp, tex = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexImage")
    mp.inputs["Scale"].default_value = (1 / size,) * 3
    shift = sum(map(ord, name))  # у каждого предмета свой кусок текстуры
    mp.inputs["Location"].default_value = (shift * 0.137 % 1, shift * 0.311 % 1, shift * 0.071 % 1)
    if grain == "x":
        mp.inputs["Rotation"].default_value = (0, math.pi / 2, 0)
    tex.image, tex.extension, tex.projection, tex.projection_blend = im, "REPEAT", "BOX", 0.3
    l.new(co, mp.inputs["Vector"])
    l.new(mp.outputs[0], tex.inputs[0])
    # цвет = свой цвет * отклонение от среднего; считаем в sRGB, как было на картинке
    power = {"wood": 1.25, "clay": 0.5, "plaster": 1.7}[kind]
    mul, gam = n.new("ShaderNodeVectorMath"), n.new("ShaderNodeGamma")
    gam.inputs["Gamma"].default_value = 2.2 * power
    mul.operation = "MULTIPLY"
    two = n.new("ShaderNodeVectorMath")
    two.operation = "SCALE"
    two.inputs["Scale"].default_value = 2.0
    l.new(tex.outputs[0], two.inputs[0])
    l.new(two.outputs[0], gam.inputs["Color"])
    l.new(gam.outputs[0], mul.inputs[0])
    mix = n.new("ShaderNodeValToRGB")  # едва заметный неровный замес
    c = srgb(*rgb)
    e = mix.color_ramp.elements
    e[0].position, e[1].position = 0.35, 0.65
    e[0].color, e[1].color = tuple(v * max(dark, 0.82) for v in c[:3]) + (1,), c
    soft = n.new("ShaderNodeTexNoise")
    soft.inputs["Scale"].default_value, soft.inputs["Detail"].default_value = 0.7 / ZOOM, 1.0
    l.new(co, soft.inputs["Vector"])
    l.new(soft.outputs[0], mix.inputs[0])
    l.new(mix.outputs[0], mul.inputs[1])
    l.new(mul.outputs[0], p.inputs["Base Color"])
    big, fine = n.new("ShaderNodeBump"), n.new("ShaderNodeBump")
    big.inputs["Strength"].default_value, big.inputs["Distance"].default_value = 0.30 * dents, 0.16 * ZOOM
    fine.inputs["Strength"].default_value, fine.inputs["Distance"].default_value = {"wood": 0.35, "clay": 0.22, "plaster": 0.6}[kind], 0.05 * ZOOM
    l.new(soft.outputs[0], big.inputs["Height"])
    l.new(tex.outputs[0], fine.inputs["Height"])
    l.new(big.outputs[0], fine.inputs["Normal"])
    if kind == "plaster":  # крупные косые складки, как на первой картинке
        turn, fold, bump = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
        turn.vector_type = "TEXTURE"
        turn.inputs["Rotation"].default_value = (0, math.radians(-22), 0)
        turn.inputs["Scale"].default_value = (1.9 * ZOOM, 1, 1.05 * ZOOM)
        fold.inputs["Scale"].default_value, fold.inputs["Detail"].default_value = 1.0, 2.0
        fold.inputs["Roughness"].default_value, fold.inputs["Distortion"].default_value = 0.40, 1.6
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.55, 0.30 * ZOOM
        l.new(co, turn.inputs["Vector"])
        l.new(turn.outputs[0], fold.inputs["Vector"])
        l.new(fold.outputs[0], bump.inputs["Height"])
        l.new(big.outputs[0], bump.inputs["Normal"])
        l.new(bump.outputs[0], fine.inputs["Normal"])
    l.new(fine.outputs[0], p.inputs["Normal"])
    _hand[name] = m
    return m


def timber(turn=False, rgb=WOOD, name=None):
    """Дерево из пластилина: волокна прочерчены стекой."""
    return hand(name or ("post" if turn else "beam"), rgb, 0.9, 0.75, "z" if turn else "x")


# ---------- форма ----------

def brick(c, size, m, R=I, power=0.13, puff=0.05):
    """Пухлый брусок с мятыми гранями. Сетка частая, поэтому он гнётся вместе с комнатой."""
    c, h = Vector(c), [s / 2 for s in size]
    r = min(min(h) * min(1.0, 0.30 + power * 1.7), 0.30)
    axes = []
    for q in h:
        inner = max(q - r, 0.0)
        k = max(1, math.ceil(2 * inner / 0.40))
        mid = [-inner + 2 * inner * i / k for i in range(k + 1)] if inner > 1e-6 else [0.0]
        axes.append([-inner - r, -inner - r * 0.41] + mid + [inner + r * 0.41, inner + r])
    verts, faces, index = [], [], {}
    seed = Vector((c.x * 0.37, c.y * 0.71, c.z * 0.53))

    def vert(p):
        key = tuple(round(v, 5) for v in p)
        if key not in index:
            core = Vector([max(-h[i] + r, min(h[i] - r, p[i])) if h[i] > r else 0.0 for i in range(3)])
            d = Vector(p) - core
            q = core + (d.normalized() * r if d.length > 1e-9 else d)
            u = [min(1.0, abs(q[i]) / h[i]) for i in range(3)]
            for i in range(3):
                a, b = u[(i + 1) % 3], u[(i + 2) % 3]
                grow = min(puff * h[i], 0.10) * (1 - a ** 4) * (1 - b ** 4)
                q[i] += math.copysign(grow, q[i]) * (u[i] > 0.6)
            w = c + R @ q
            w += noise.noise_vector(w * 0.9 + seed) * min(0.10, 0.22 * min(h)) * LUMP
            index[key] = len(verts)
            verts.append(w)
        return index[key]

    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3
        for s in (-1, 1):
            for a in range(len(axes[i]) - 1):
                for b in range(len(axes[j]) - 1):
                    quad = []
                    for da, db in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = [0.0] * 3
                        p[k], p[i], p[j] = s * h[k], axes[i][a + da], axes[j][b + db]
                        quad.append(vert(p))
                    faces.append(tuple(quad if s > 0 else quad[::-1]))
    return mesh("b", verts, faces, m, None)


def text(s, c, size, m, R=I, depth=0.05, bevel=None, wonky=1.0):
    """Буквы из колбасок: каждая чуть повёрнута и стоит не на линии."""
    rng = np.random.default_rng(len(s) * 7 + ord(s[0]))
    c, made, x = Vector(c), [], 0.0
    b = size * 0.055 if bevel is None else bevel
    for ch in s:
        if ch == " ":
            x += size * 0.42
            continue
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = ch, size, depth, b, 3, -b * 0.35
        cu.align_x, cu.align_y = "CENTER", "CENTER"
        o = bpy.data.objects.new("t", cu)
        bpy.context.collection.objects.link(o)
        bpy.context.view_layer.update()
        w = o.dimensions.x
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o, do_unlink=True)
        me.materials.clear()
        me.materials.append(m)
        o = bpy.data.objects.new("t", me)
        bpy.context.collection.objects.link(o)
        made.append((o, x + w / 2, rng.uniform(-1, 1, 3) * wonky))
        x += w + size * 0.09
    for o, px, (a, dz, k) in made:
        spot = c + R @ Vector((px - (x - size * 0.09) / 2, 0, dz * size * 0.03))
        o.data.transform(Matrix.Translation(spot) @ (R @ rot(y=a * 1.5) @ Matrix.Rotation(math.pi / 2, 3, "X")).to_4x4() @ Matrix.Scale(1 + k * 0.07, 4))
    return [o for o, *_ in made]


def warp(p):
    """Кривизна комнаты: одно поле на всё, поэтому предметы не отрываются друг от друга. У пола стихает.

    На синусах, а не на шуме: шум Blender от запуска к запуску другой, а игре нужны точные места.
    """
    x, z, d = p[0], p[2], p[1] * 0.05
    sx = 0.15 * math.sin(1.05 * z + 0.31 * x + 1.7 + d) + 0.10 * math.sin(0.62 * x - 0.55 * z + 0.4) + 0.045 * math.sin(2.3 * z + 1.1 * x)
    sz = 0.15 * math.sin(0.83 * x + 0.37 * z + 2.9 + d) + 0.09 * math.sin(1.37 * x - 0.45 * z + 5.1) + 0.045 * math.sin(2.6 * x + 0.9 * z)
    up = max(0.0, min(1.0, (z - FLOOR) / 2.2))
    up = up * up * (3 - 2 * up)
    sx, sz = sx * BEND, sz * BEND
    return Vector((x + sx * (0.35 + 0.65 * up), p[1], z + sz * up))


def warp_all():
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        me = o.data
        me.transform(o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = np.array([warp(v) for v in co.reshape(-1, 3).tolist()], np.float32)
        me.vertices.foreach_set("co", co.ravel())
        me.update()


def bend(objects, fn):
    for o in objects:
        for v in o.data.vertices:
            v.co = fn(v.co)


def at(px, py, y=0.0):
    """Точка на глубине y, которая попадёт в пиксель (px, py)."""
    k = (FAR + y) / FAR
    return Vector(((px - W / 2) / 100 * k, y, UP + ((H / 2 - py) / 100 - UP) * k))


def pixel(p):
    k = FAR / (FAR + p[1])
    return round(p[0] * k * 100 + W / 2), round(H / 2 - (UP + (p[2] - UP) * k) * 100)


def sausage(points, r, m, flat=(0, 1, 0.02), seg=18, steps=8, lump=0.03, thick=None):
    k = len(points)
    return limb("s", points, [r] * k, [thick or r] * k, flat, m, None, seg, steps, lump, points[0][0])


def plaster():
    """Штукатурка первой комнаты: ровный тёплый цвет и мягкие косые складки."""
    return hand("wall", WALL, 0.95, 0.8, None, 0.6, "plaster")


def plaster_wall(depth=lambda x: BACK):
    """Глиняная стена: наляпана ладонями, с большими буграми."""
    nx, nz, w = 260, 90, 21.0
    vs, fs = [], []
    for i in range(nx + 1):
        for j in range(nz + 1):
            p = Vector((-w + 2 * w * i / nx, 0, -6.5 + 14.0 * j / nz))
            y = depth(p.x) + 0.16 * noise.noise(p * 0.38) + 0.06 * noise.noise(Vector((p.x * 0.8 + p.z * 0.5, 5, p.z * 1.5)))
            vs.append(p + Vector((0, y, 0)))
    for i in range(nx):
        for j in range(nz):
            a = i * (nz + 1) + j
            fs.append((a, a + nz + 1, a + nz + 2, a + 1))
    return mesh("wall", vs, fs, plaster(), None)


def planks():
    """Толстые кривые доски."""
    rng = np.random.default_rng(3)
    brick((0, -3, FLOOR - 0.85), (46, 16, 0.6), hand("under", (34, 22, 20)), puff=0)
    tones = [timber(False, c, "plank%d" % i) for i, c in enumerate([(112, 78, 62), (120, 84, 66), (104, 72, 58)])]
    for j in range(7):
        x = -22.0 - rng.uniform(0, 5)
        while x < 22:
            w = rng.uniform(5, 9)
            brick((x + w / 2, BACK - 1.0 - j * 1.75, FLOOR - 0.30), (w - 0.10, 1.68, 0.56), tones[rng.integers(3)], rot(z=rng.uniform(-0.6, 0.6)), 0.12, 0.05)
            x += w


# ---------- свет и вывод ----------

def set_scene():
    """Тёплый ключевой свет слева сверху, прохладные тени: как в кукольном кино."""
    stage(W, H)
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    cam = bpy.context.scene.camera
    cam.location = (0, -FAR, UP)
    cam.data.angle = 2 * math.atan(W / 200.0 / FAR)
    cam.data.shift_y = -UP / (W / 100.0)
    cam.data.clip_end = 300
    bg = next(x for x in bpy.context.scene.world.node_tree.nodes if x.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.78, 0.68, 0.60, 1)
    bg.inputs[1].default_value = 0.62
    bpy.context.scene.render.resolution_percentage = int(os.environ.get("PCT", 100))
    for px in (300, 1500, 2700):
        lamp(px - 500, -900, -16, 11.0, 1900, (1.0, 0.89, 0.76), at(px + 300, 760, 2))


def lamp(px, py, y, size, power, color, aim):
    d = bpy.data.lights.new("lamp", "AREA")
    d.size, d.energy, d.color = size, power, color
    o = bpy.data.objects.new("lamp", d)
    bpy.context.collection.objects.link(o)
    o.location = at(px, py, y)
    o.rotation_euler = (aim - o.location).to_track_quat("-Z", "Y").to_euler()


def layer(path, box=None, only=None, clear=False):
    """Снимает кадр или его вырезку. only: видны только эти предметы, остальные их заслоняют и дают свет и тень."""
    crop = os.environ.get("CROP")  # проба: вырезка фона в полном размере, "x0,y0,x1,y1,файл"
    if crop:
        *box, path = crop.split(",")
        box, clear, only = tuple(map(int, box)), False, None
    sc = bpy.context.scene
    r = sc.render
    shapes = [o for o in bpy.data.objects if o.type == "MESH"]
    seen = {o: o.visible_camera for o in shapes}
    if only is not None:
        for o in shapes:
            if o in only:
                o.visible_camera = True
            else:  # заслоняют, но сами не видны: стол не просвечивает сквозь пол, дверь сквозь косяк
                o.is_holdout = True
    r.film_transparent = clear
    x0, y0, x1, y1 = box or (0, 0, W, H)
    r.use_border = r.use_crop_to_border = box is not None
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, x1 / W, 1 - y1 / H, 1 - y0 / H
    s = r.image_settings
    s.file_format, s.color_mode, r.filepath = "PNG", "RGBA", os.path.join(os.environ.get("TEMP", "/tmp"), "claypin_layer.png")
    bpy.ops.render.render(write_still=True)
    for o, v in seen.items():
        o.visible_camera, o.is_holdout = v, False
    grade(r.filepath, os.path.join(ROOT, "assets", path), (x0, y0, x1, y1), clear)
    if crop:
        sys.exit()


def grade(src, dst, box, clear):
    im = bpy.data.images.load(src, check_existing=False)
    im.colorspace_settings.name, im.alpha_mode = "Non-Color", "CHANNEL_PACKED"
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    rgb = px[..., :3]
    gray = (rgb @ np.array([0.3, 0.59, 0.11], np.float32))[..., None]
    rgb = (gray + (rgb - gray) * SATURATION) * GAIN
    x0, y0, x1, y1 = box  # края кадра уходят в тень
    u = np.linspace(x0, x1, w)[None, :] / W * 2 - 1
    v = np.linspace(y1, y0, h)[:, None] / H * 2 - 1
    shade = 1 - 0.22 * np.clip(np.abs(u) - 0.72, 0, 1) / 0.28 - 0.20 * np.clip(-v - 0.35, 0, 1) - 0.12 * np.clip(v - 0.5, 0, 1)
    px[..., :3] = np.clip(rgb * shade[..., None], 0, 1)
    out = bpy.data.images.new("graded", w, h, alpha=True)
    out.colorspace_settings.name, out.alpha_mode = "Non-Color", "CHANNEL_PACKED"
    out.pixels.foreach_set(px.astype(np.float32).ravel())
    if (w, h) != (x1 - x0, y1 - y0):
        out.scale(x1 - x0, y1 - y0)
    out.filepath_raw, out.file_format = dst, "PNG" if clear else "JPEG"
    out.save(quality=93)
    print("SAVED", dst, w, h, (px[..., :3].mean((0, 1)) * 255).round())


def miniature(build, c, scale, R=I):
    """Полка или шкафчик с крупного плана, уменьшенные до размера в комнате."""
    old = set(bpy.data.objects)
    keep = {k: getattr(props, k) for k in ("stage", "shoot", "wall", "brick", "mat", "wood", "text")}
    props.stage = props.shoot = props.wall = lambda *a, **k: None
    props.brick = lambda c, size, m, R=I, power=0.13: brick(c, size, m, R, power, 0.02)
    props.text = lambda s, c, size, m, R=I, *a, **k: text(s, c, size, m, R, 0.03, size * 0.02)
    props.mat = lambda name, rgb, dark=0.7, rough=0.55, **k: hand("mini_" + name, rgb, max(dark, 0.7), rough)
    props.wood = lambda name="wood", *a, **k: timber(name == "wood_v")
    build()
    for k, v in keep.items():
        setattr(props, k, v)
    made = set(bpy.data.objects) - old
    M = Matrix.Translation(c) @ R.to_4x4() @ Matrix.Scale(scale, 4)
    for o in made:
        o.data.transform(M)
        o.visible_camera = True
    r = bpy.context.scene.render
    r.use_border = r.use_crop_to_border = r.film_transparent = False
    return made


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)

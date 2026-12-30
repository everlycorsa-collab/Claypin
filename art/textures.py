"""Большие бесшовные текстуры из чистых кусков первого фона лобби: штукатурка, дерево, глина.

blender -b --factory-startup -P art/textures.py
Куски сшиваются внахлёст по самому незаметному шву (image quilting). Хранится отклонение от среднего
цвета (0.5 = средний), поэтому любой пластилин можно покрасить в свой цвет.
"""
import bpy, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "assets", "source", "office_lobby_bg_level_1_mvp.png")
OUT = os.path.join(HERE, "textures")
JOBS = {  # куски (x0, y0, x1, y1), сторона текстуры, блок, нахлёст, насколько крупные перепады света убрать
    "plaster": ([(2715, 262, 3210, 440), (1012, 712, 1262, 975), (1995, 590, 2190, 688)], 1500, 96, 34, 60),
    "wood": ([(1560, 760, 1785, 1000), (1510, 440, 1785, 505), (1640, 640, 1785, 1000)], 1000, 56, 20, 45),
    "clay": ([(2040, 942, 2176, 1034), (706, 860, 785, 1090)], 700, 44, 16, 14),
}


def blur(a, r):
    for axis in (0, 1):
        p = np.pad(a, [(r + 1, r) if i == axis else (0, 0) for i in range(3)], mode="reflect")
        c = np.cumsum(p, axis=axis, dtype=np.float64)
        n = a.shape[axis]
        a = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis) - np.take(c, range(n), axis)) / (2 * r + 1)
    return a


def seam(err):
    """Маска: слева от самого дешёвого пути сверху вниз остаётся старое."""
    cost = err.copy()
    for i in range(1, len(cost)):
        left, right = np.roll(cost[i - 1], 1), np.roll(cost[i - 1], -1)
        left[0] = right[-1] = np.inf
        cost[i] += np.minimum(np.minimum(left, cost[i - 1]), right)
    mask, j = np.zeros(err.shape), int(np.argmin(cost[-1]))
    for i in range(len(cost) - 1, -1, -1):
        mask[i, j:] = 1
        if i:
            lo = max(0, j - 1)
            j = lo + int(np.argmin(cost[i - 1, lo:j + 2]))
    return (mask + np.roll(mask, 1, 1) * (np.arange(err.shape[1]) > 0)) / 2


def quilt(patches, side, b, o, rng, tries):
    step = b - o
    odds = np.array([p.shape[0] * p.shape[1] * p.std() for p in patches])  # складкам чаще, чем гладкому
    odds /= odds.sum()
    out = np.ones((side + b, side + b, 3))
    for y in range(0, side, step):
        for x in range(0, side, step):
            best, pick = np.inf, None
            for _ in range(tries):
                p = patches[rng.choice(len(patches), p=odds)]
                i, j = rng.integers(p.shape[0] - b + 1), rng.integers(p.shape[1] - b + 1)
                q = p[i:i + b, j:j + b]
                old = out[y:y + b, x:x + b]
                e = (((q[:, :o] - old[:, :o]) ** 2).sum() if x else 0) + (((q[:o] - old[:o]) ** 2).sum() if y else 0)
                if e < best:
                    best, pick = e, q
            old, m = out[y:y + b, x:x + b], np.ones((b, b))
            if x:
                m[:, :o] *= seam(((pick[:, :o] - old[:, :o]) ** 2).sum(2))
            if y:
                m[:o] *= seam(((pick[:o] - old[:o]) ** 2).sum(2).T).T
            out[y:y + b, x:x + b] = old * (1 - m[..., None]) + pick * m[..., None]
    # края перетекают друг в друга, чтобы текстура повторялась без стыка
    n, k = b // 2, np.linspace(0, 1, b // 2)
    out[:n] = out[:n] * k[:, None, None] + out[side:side + n] * (1 - k[:, None, None])
    out[:, :n] = out[:, :n] * k[None, :, None] + out[:, side:side + n] * (1 - k[None, :, None])
    return out[:side, :side]


im = bpy.data.images.load(os.path.abspath(SRC))
im.colorspace_settings.name = "Non-Color"
w, h = im.size
a = np.empty(w * h * 4, np.float32)
im.pixels.foreach_get(a)
a = a.reshape(h, w, 4)[::-1, :, :3]
os.makedirs(OUT, exist_ok=True)
for name, (boxes, side, b, o, r) in JOBS.items():
    patches = []
    for x0, y0, x1, y1 in boxes:
        p = a[y0:y1, x0:x1].astype(np.float64)
        p = p / blur(p, min(r, min(p.shape[:2]) - 2))
        if name == "plaster":  # случайный блик или обрывок чужого предмета смягчаем
            p = 1 + np.tanh((p - 1) / 0.07) * 0.07
        if min(p.shape[:2]) >= b:
            patches.append(p)
    t = quilt(patches, side, b, o, np.random.default_rng(4), 14 if name == "plaster" else 140)  # меньше проб: иначе выбираются одни гладкие куски
    print("TEXTURE", name, len(patches), "std", t.std().round(3))
    px = np.ones((side, side, 4), np.float32)
    px[..., :3] = np.clip(t * 0.5, 0, 1)[::-1]
    out = bpy.data.images.new(name, side, side)
    out.colorspace_settings.name = "Non-Color"
    out.pixels.foreach_set(px.ravel())
    out.filepath_raw, out.file_format = os.path.join(OUT, name + ".png"), "PNG"
    out.save()

"""blender -b -P sheet.py -- выход.png колонки путь путь ...  (склейка кадров на цвете стены)"""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
out, cols, files = a[0], int(a[1]), a[2:]
S = 512
def load(p):
    im = bpy.data.images.load(os.path.abspath(p)); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "STRAIGHT"
    w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    r = np.zeros((S, S, 4), np.float32); H, W = min(h, S), min(w, S); r[:H, (S - W) // 2:(S - W) // 2 + W] = px[:H, :W]; return r
rows = -(-len(files) // cols)
sheet = np.ones((rows * S, cols * S, 4), np.float32); sheet[..., :3] = (0.72, 0.62, 0.48)
for i, f in enumerate(files):
    p = load(f); y = (rows - 1 - i // cols) * S; x = (i % cols) * S
    sheet[y:y + S, x:x + S, :3] = sheet[y:y + S, x:x + S, :3] * (1 - p[..., 3:]) + p[..., :3] * p[..., 3:]
im = bpy.data.images.new("s", cols * S, rows * S); im.colorspace_settings.name = "Non-Color"
im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = os.path.abspath(out); im.file_format = "PNG"; im.save()

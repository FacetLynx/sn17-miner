"""One object-relative detail sheet for the first draft only."""
import io
import numpy as np
from PIL import Image, ImageFilter
from .images import data_url, to_jpeg

INVENTORY = (
    "Before geometry, put a compact PARTS comment in the JS module. For each distinct assembly record "
    "count, proportional dimensions, anchor or contact, color/material, and any legible markings. "
    "Use the full photo for pose, relative size, open spaces and occlusion. Derive related dimensions "
    "from shared anchors. Inspect edge profiles, seams, gaps and joints before coding. "
    "Verify the finished geometry against the inventory, including parts visible only in profile."
)


def bounds(image):
    a = np.asarray(image.resize((256, 256)), dtype=np.float32)
    rim = np.concatenate((a[0], a[-1], a[:, 0], a[:, -1]))
    bg = np.median(rim, axis=0)
    if (np.linalg.norm(rim - bg, axis=1) > 30).mean() > .1:
        return None
    mask = np.linalg.norm(a - bg, axis=2) > 30
    if not .002 < mask.mean() < .9:
        return None
    box = Image.fromarray(mask.astype('uint8') * 255).filter(ImageFilter.MedianFilter(3)).getbbox()
    if not box or min(box[:2]) == 0 or max(box[2:]) == 256:
        return None
    x, y, r, b = [round(n * image.size[i % 2] / 256) for i, n in enumerate(box)]
    if min(r - x, b - y) < 16:
        return None
    return x, y, r, b


def spans(n):
    step = {1: 0, 2: .44, 4: .23}[n]
    return [(i * step, 1 - (n - 1 - i) * step) for i in range(n)]


def evidence(raw):
    photo = Image.open(io.BytesIO(raw)).convert("RGB")
    box = bounds(photo)
    if box is None:
        return [dict(type="input_text", text=INVENTORY)]
    x, y, r, b = box
    w, h = r - x, b - y
    nx, ny = (4, 1) if w > 1.8 * h else (1, 4) if h > 1.8 * w else (2, 2)
    order = "left to right" if nx == 4 else "top to bottom" if ny == 4 else "top left, top right, bottom left, bottom right"
    sheet = Image.new("RGB", (1024, 1024), "#42474c")
    for j, (top, bottom) in enumerate(spans(ny)):
        for i, (left, right) in enumerate(spans(nx)):
            tile = photo.crop((round(x + left*w), round(y + top*h), round(x + right*w), round(y + bottom*h)))
            scale = 506 / max(tile.size)
            tile = tile.resize(tuple(max(1, round(n * scale)) for n in tile.size), Image.Resampling.LANCZOS)
            pos = j * nx + i
            sheet.paste(tile, (512 * (pos % 2) + (512 - tile.width)//2, 512 * (pos//2) + (512 - tile.height)//2))
    note = (f"Approximate projected bounds {w} by {h} pixels. The following 2x2 sheet shows overlapping "
            f"regions of the SAME photo in reading order ({order}). Ignore padding and count overlaps once. "
            "These are image measurements, not physical dimensions. " + INVENTORY)
    return [dict(type="input_text", text=note), dict(type="input_image", image_url=data_url(to_jpeg(sheet)), detail="high")]

# -*- coding: utf-8 -*-
"""Render the control surface without matplotlib.

The figure is a heat map of the Mamdani control surface plus its zero contour.
This is the fallback used when matplotlib is missing; the figure that goes into
the slides is the one make_figures.py writes. Output: figures/fig2_surface_alt.png.

Usage:  python render_surface.py
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fuzzy_o2 as F

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "figures", "fig2_surface_alt.png")
FONT = r"C:\Windows\Fonts\DejaVuSans.ttf"
FONT_B = r"C:\Windows\Fonts\DejaVuSans-Bold.ttf"

# ---------------------------------------------------------------- data
ctrl = F.MamdaniController()
E, D, Z = ctrl.surface()          # E (121,), D (121,), Z[i, j] = f(E[i], D[j])
V = Z * 1000.0                    # in 10^-3 units
VMIN, VMAX = -1.3, 1.3

# ---------------------------------------------------------------- colormap
# ColorBrewer RdBu reversed, the ramp matplotlib calls RdBu_r
ANCHORS = ["#053061", "#2166ac", "#4393c3", "#92c5de", "#d1e5f0",
           "#f7f7f7", "#fddbc7", "#f4a582", "#d6604d", "#b2182b", "#67001f"]


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def build_lut(n=256):
    pos = np.linspace(0, 1, len(ANCHORS))
    cols = np.array([hex_rgb(a) for a in ANCHORS], dtype=float)
    xs = np.linspace(0, 1, n)
    out = np.stack([np.interp(xs, pos, cols[:, k]) for k in range(3)], axis=1)
    return out.astype(np.uint8)


LUT = build_lut()

# ---------------------------------------------------------------- geometry
W, H = 860, 620
X0, Y0, X1, Y1 = 108, 72, 660, 528          # plot box in pixels
CB_X0, CB_W = 692, 17

img = Image.new("RGB", (W, H), "white")
drw = ImageDraw.Draw(img)

f_ticks = ImageFont.truetype(FONT, 17)
f_label = ImageFont.truetype(FONT, 19)
f_title = ImageFont.truetype(FONT, 17)
f_cbar = ImageFont.truetype(FONT, 15)


def x2px(e):
    return X0 + (e - E[0]) / (E[-1] - E[0]) * (X1 - X0)


def y2px(de):
    return Y1 - (de - D[0]) / (D[-1] - D[0]) * (Y1 - Y0)


# ---------------------------------------------------------------- heat map
idx = np.clip((V - VMIN) / (VMAX - VMIN) * 255, 0, 255).astype(np.uint8)
rgb = LUT[idx]                                # (e, de, 3)
rgb = np.transpose(rgb, (1, 0, 2))            # (de, e, 3): row = de, col = e
rgb = rgb[::-1]                               # row 0 at the top = largest de
small = Image.fromarray(rgb, "RGB")
box = small.resize((X1 - X0, Y1 - Y0), Image.BICUBIC)
img.paste(box, (X0, Y0))

# ---------------------------------------------------------------- zero contour
segs = []
ny, nx = V.shape
LVL = 1e-6          # not exactly 0: the "hold" plateau is exactly 0 and would
                    # otherwise draw a contour along its own edge
for i in range(nx - 1):
    for j in range(ny - 1):
        v = [V[i, j] - LVL, V[i + 1, j] - LVL, V[i + 1, j + 1] - LVL, V[i, j + 1] - LVL]
        p = [(E[i], D[j]), (E[i + 1], D[j]), (E[i + 1], D[j + 1]), (E[i], D[j + 1])]
        pts = []
        for k in range(4):
            a, b = v[k], v[(k + 1) % 4]
            if (a > 0) != (b > 0):
                t = a / (a - b)
                ax_, ay_ = p[k]
                bx_, by_ = p[(k + 1) % 4]
                pts.append((ax_ + t * (bx_ - ax_), ay_ + t * (by_ - ay_)))
        if len(pts) == 2:
            segs.append((pts[0], pts[1]))
        elif len(pts) == 4:
            segs.append((pts[0], pts[1]))
            segs.append((pts[2], pts[3]))

for (ex0, dy0), (ex1, dy1) in segs:
    drw.line([(x2px(ex0), y2px(dy0)), (x2px(ex1), y2px(dy1))], fill=(20, 20, 20), width=2)

# ---------------------------------------------------------------- axes
drw.line([(X0, Y1), (X1, Y1)], fill=(40, 40, 40), width=2)     # x spine
drw.line([(X0, Y0), (X0, Y1)], fill=(40, 40, 40), width=2)     # y spine

for e in range(-4, 5):
    px = x2px(e)
    drw.line([(px, Y1), (px, Y1 + 7)], fill=(40, 40, 40), width=2)
    lab = f"{e}"
    wd = drw.textlength(lab, font=f_ticks)
    drw.text((px - wd / 2, Y1 + 12), lab, font=f_ticks, fill=(20, 20, 20))

for de in np.arange(-1.5, 1.51, 0.5):
    py = y2px(de)
    drw.line([(X0 - 7, py), (X0, py)], fill=(40, 40, 40), width=2)
    lab = ("%g" % de)
    wd = drw.textlength(lab, font=f_ticks)
    drw.text((X0 - 12 - wd, py - 9), lab, font=f_ticks, fill=(20, 20, 20))

drw.text(((X0 + X1) / 2 - 58, Y1 + 42), "error e  [%]", font=f_label, fill=(20, 20, 20))
ylab = Image.new("RGBA", (150, 26), (255, 255, 255, 0))
d2 = ImageDraw.Draw(ylab)
d2.text((0, 0), "de/dt  [%/s]", font=f_label, fill=(20, 20, 20))
ylab = ylab.rotate(90, expand=True)
img.paste(ylab, (16, int((Y0 + Y1) / 2 - ylab.height / 2)), ylab)

title = "control surface   ΔFiO₂  [10⁻³ per second]"
tw = drw.textlength(title, font=f_title)
drw.text(((X0 + X1) / 2 - tw / 2, 30), title, font=f_title, fill=(20, 20, 20))

# ---------------------------------------------------------------- colour bar
grad = np.linspace(VMAX, VMIN, Y1 - Y0, dtype=np.float32)[:, None]
gidx = np.clip((grad - VMIN) / (VMAX - VMIN) * 255, 0, 255).astype(np.uint8)
grgb = LUT[gidx][:, 0, :]
img.paste(Image.fromarray(grgb[:, None, :].repeat(CB_W, axis=1), "RGB"), (CB_X0, Y0))
drw.rectangle([CB_X0, Y0, CB_X0 + CB_W, Y1], outline=(40, 40, 40), width=1)

for v in (-1.0, -0.5, 0.0, 0.5, 1.0):
    py = Y1 - (v - VMIN) / (VMAX - VMIN) * (Y1 - Y0)
    drw.line([(CB_X0 + CB_W, py), (CB_X0 + CB_W + 6, py)], fill=(40, 40, 40), width=1)
    drw.text((CB_X0 + CB_W + 10, py - 9), ("%g" % v), font=f_cbar, fill=(20, 20, 20))

clab = Image.new("RGBA", (130, 24), (255, 255, 255, 0))
d3 = ImageDraw.Draw(clab)
d3.text((0, 0), "ΔFiO₂", font=f_cbar, fill=(20, 20, 20))
clab = clab.rotate(90, expand=True)
img.paste(clab, (CB_X0 + 62, int((Y0 + Y1) / 2 - clab.height / 2)), clab)

os.makedirs(os.path.dirname(OUT), exist_ok=True)

# trim the white margin, like matplotlib's bbox_inches="tight"
arr = np.asarray(img.convert("L"))
mask = arr < 250
rows = np.where(mask.any(axis=1))[0]
cols = np.where(mask.any(axis=0))[0]
pad = 8
box = (max(cols[0] - pad, 0), max(rows[0] - pad, 0),
       min(cols[-1] + pad, img.width), min(rows[-1] + pad, img.height))
img = img.crop(box)

img.save(OUT)
print("saved", OUT, img.size)

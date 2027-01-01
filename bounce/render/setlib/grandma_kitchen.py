"""grandma_kitchen: the inside of the cottage (saved set; metadata in grandma_kitchen.json). The ceiling is 11 studs high.

A table behind the actors (y -5.7), cupboards, stove and fridge along the back wall, a window with a view of the garden.
Every wall and the ceiling are cutaways.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, cutaway

X, Y0, Y1, H = 13.0, -13.0, 12.0, 11.0


def build(rng, lk):
    F = Batch("gk_floor")                                       # real floor boards
    tones = [mat("gk_board%d" % i, c, 0.45) for i, c in enumerate(("#a9764a", "#9d6b41", "#b58255", "#a26f45"))]
    y = -44.0
    while y < 44:
        x = -44.0 + rng.uniform(0, 6)
        while x < 44:
            w = rng.uniform(7, 12)
            F.box((x + w / 2, y + 0.75, -0.1), (w - 0.05, 1.45, 0.2), rng.choice(tones))
            x += w
        y += 1.5
    F.box((0, 0, -0.25), (100, 100, 0.2), mat("gk_gap", "#5e3d22", 0.8))
    F.build()
    paper, paper2, wood = mat("gk_paper", "#cfe3d6", 0.85), mat("gk_paper2", "#c1d9ca", 0.85), mat("gk_wood", "#7d4f2e", 0.5)
    trim, cup, top = mat("trim", "#fff8ec", 0.5), mat("gk_cupboard", "#4f8f8b", 0.5), mat("gk_top", "#e9dcc6", 0.3)
    knob, steel, dark = mat("gk_knob", "#f2c14e", 0.3), mat("gk_steel", "#dfe5ea", 0.25), mat("gk_dark", "#2b2f36", 0.3)

    def wall(name, center, along, length, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        k = int(length)
        for i in range(k):                                      # striped wallpaper over white panels
            o = -length / 2 + (i + 0.5) * length / k
            pos = (cx + (o if along == "x" else 0), cy + (o if along == "y" else 0))
            sz = (length / k, 0.5) if along == "x" else (0.5, length / k)
            B.box((pos[0], pos[1], 3.0 + (H - 3.0) / 2), (sz[0], sz[1], H - 3.0), paper if i % 2 else paper2)
            B.box((pos[0], pos[1], 1.5), (sz[0] * 0.97 if along == "x" else 0.56, 0.56 if along == "x" else sz[1] * 0.97, 3.0), trim)
        for z, t in ((3.1, 0.3), (0.3, 0.6), (H - 0.25, 0.5)):
            B.box((cx, cy, z), (length, 0.8, t) if along == "x" else (0.8, length, t), trim)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        y = Y0 + 0.3
        B.box((0, y + 0.1, 6.6), (6.4, 0.5, 5.0), trim)             # the window and the garden behind it
        B.box((0, y + 0.36, 6.6), (5.6, 0.05, 4.2), emit_mat("gk_sky", "#a8d8f5", 0.95))
        B.box((0, y + 0.40, 5.0), (5.6, 0.04, 1.0), emit_mat("gk_lawn", "#7cc05a", 0.8))
        for x, r in ((-1.8, 1.0), (1.5, 1.3)):
            B.box((x, y + 0.42, 5.9), (r * 1.5, 0.04, r * 1.4), emit_mat("gk_tree", "#4fa24b", 0.75))
        for dx, dz, sx, sz in ((0, 0, 0.22, 4.2), (0, 0, 5.6, 0.22)):
            B.box((dx, y + 0.5, 6.6 + dz), (sx, 0.16, sz), trim)
        red = mat("gk_curtain", "#d8574a", 0.8)
        for s in (-1, 1):
            for i in range(4):
                B.box((s * (2.2 + i * 0.36), y + 0.75 + 0.1 * (i % 2), 6.7), (0.34, 0.24, 5.0), red)
        B.box((0, y + 0.8, 9.4), (7.4, 0.3, 0.9), red)
        for x0, x1 in ((-12.6, -3.9), (3.9, 9.0)):                # cupboards below and above
            n = max(1, int((x1 - x0) / 2.1))
            w = (x1 - x0) / n
            B.box(((x0 + x1) / 2, y + 1.35, 1.6), (x1 - x0, 2.4, 3.2), cup)
            B.box(((x0 + x1) / 2, y + 1.45, 3.35), (x1 - x0 + 0.1, 2.8, 0.3), top)
            B.box(((x0 + x1) / 2, y + 0.9, 8.3), (x1 - x0, 1.5, 2.8), cup)
            for i in range(n):
                cx = x0 + (i + 0.5) * w
                B.box((cx, y + 2.58, 1.6), (w * 0.82, 0.1, 2.5), mat("gk_door", "#5ea09b", 0.5))
                B.box((cx, y + 1.68, 8.3), (w * 0.82, 0.1, 2.2), mat("gk_door", "#5ea09b", 0.5))
                B.box((cx + w * 0.3, y + 2.7, 1.9), (0.2, 0.2, 0.2), knob)
                B.box((cx + w * 0.3, y + 1.8, 7.6), (0.2, 0.2, 0.2), knob)
        B.box((11.0, y + 1.5, 4.1), (3.4, 2.8, 8.2), steel)        # fridge with drawings on it
        B.box((11.0, y + 2.92, 5.6), (3.3, 0.08, 0.1), dark)
        B.box((9.8, y + 3.0, 4.6), (0.16, 0.2, 1.4), dark)
        for (x, z, c) in ((11.4, 7.0, "#ffd23f"), (10.6, 4.2, "#f28482"), (12.0, 3.4, "#7fb7e8")):
            B.box((x, y + 2.95, z), (0.9, 0.06, 0.9), mat("gk_note" + c[1:], c, 0.8))
        B.box((-7.2, y + 1.45, 1.75), (3.2, 2.7, 3.5), steel)      # stove
        B.box((-7.2, y + 2.85, 1.6), (2.3, 0.08, 1.5), dark)
        for x in (-7.9, -6.5):
            B.cone((x, y + 1.4, 3.52), 0.55, 0.55, 0.06, dark, sides=16)
        B.cone((-7.9, y + 1.4, 3.6), 0.6, 0.65, 0.9, mat("gk_pot", "#d8574a", 0.35), sides=16)
        for i, c in enumerate(("#e76f51", "#f4a261", "#2a9d8f")):   # jars on the counter
            B.cone((4.8 + i * 1.1, y + 1.4, 3.5), 0.4, 0.4, 0.95, mat("gk_jar%d" % i, c, 0.35), sides=12)

    def side(s):
        def fn(B):
            x = s * (X - 0.35)
            for i, (yy, z, w, h, c) in enumerate(((-6.0, 6.8, 2.4, 3.0, "#f4a261"), (-2.0, 7.2, 2.0, 2.2, "#7fb7e8"), (2.0, 6.6, 2.4, 2.8, "#f28482"))):
                B.box((x, yy, z), (0.3, w + 0.5, h + 0.5), wood)
                B.box((x - s * 0.12, yy, z), (0.2, w, h), mat("gk_pic%d" % i, c, 0.7))
                B.box((x - s * 0.2, yy, z - h * 0.15), (0.12, w * 0.45, h * 0.5), trim)
        return fn

    wall("gk_back", (0, Y0 - 0.25), "x", 2 * X, (0, Y0, 0), (0, 1, 0), back)
    wall("gk_front", (0, Y1 + 0.25), "x", 2 * X, (0, Y1, 0), (0, -1, 0))
    wall("gk_left", (-X - 0.25, (Y0 + Y1) / 2), "y", Y1 - Y0, (-X, 0, 0), (1, 0, 0), side(-1))
    wall("gk_right", (X + 0.25, (Y0 + Y1) / 2), "y", Y1 - Y0, (X, 0, 0), (-1, 0, 0), side(1))
    T = Batch("gk_table")
    T.box((0, -5.7, 2.8), (11.0, 4.0, 0.36), wood)
    for x in (-4.9, 4.9):
        for y in (-7.2, -4.2):
            T.box((x, y, 1.3), (0.5, 0.5, 2.7), wood)
    for i in range(11):                                         # checked runner on the table
        for j in range(2):
            T.box((-5.0 + i, -6.2 + j, 2.995), (1.0, 1.0, 0.04), mat("gk_red", "#d8574a", 0.8) if (i + j) % 2 else trim)
    T.build()
    R = Batch("gk_rug")
    for r, c in ((6.4, "#d8574a"), (5.6, "#f6e7cf"), (4.6, "#4f8f8b")):
        R.cone((0, 2.0, 0.0), r, r, 0.05 + (6.4 - r) * 0.02, mat("gk_rug" + c[1:], c, 0.95), sides=40)
    R.build()
    C = Batch("gk_ceiling")
    C.box((0, 0, H + 0.2), (2 * X + 60, Y1 - Y0 + 60, 0.4), mat("gk_ceil", "#efe9dd", 0.9))
    for x in (-9, -3, 3, 9):
        C.box((x, 0, H - 0.15), (0.7, Y1 - Y0, 0.5), wood)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, 3.0, H - 0.6), (14.0, 9.0), 620.0, "#fff1dd", shadow=True)
    K.area_light((0, Y0 + 1.6, 6.8), (6.0, 4.5), 260.0, "#dcefff", shadow=False, rot=(math.radians(90), 0, 0))
    K.area_light((-7.0, Y1 + 6.0, 9.0), (12.0, 8.0), 520.0, "#ffe9cf", shadow=False, rot=(math.radians(-68), 0, math.radians(-25)))

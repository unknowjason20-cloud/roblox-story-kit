"""cottage_yard: the front yard of a small cottage (saved set; metadata in cottage_yard.json).

The house itself is not here: put it in the beat with {"prop": "cottage", "pos": [0, 0, 0], ...} (core/breaking.py), so that it can
break. Its floor and the furniture inside are here. The camera sits on the +y side, over the path and the street.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat


def build(rng, lk):
    grass, path, road, walk = S.grass_mat("yard_grass"), S.concrete_mat("yard_path"), S.asphalt_mat("yard_road"), S.concrete_mat("yard_walk")
    white, wood = mat("white", "#f6f6f4", 0.55), mat("table_wood", "#6e3b1f", 0.5)
    G = Batch("yard_ground")
    G.box((0, 0, -0.5), (1200, 1200, 1.0), grass)
    G.box((0, 22.5, 0.02), (4.4, 29.0, 0.1), path)
    G.box((0, 39.5, 0.05), (900, 4.0, 0.24), walk)
    G.box((0, 47.5, 0.02), (900, 12.0, 0.1), road)
    G.box((0, 0, 0.06), (19.0, 17.0, 0.12), mat("yard_floor", "#a8683a", 0.5))
    G.box((0, 9.2, 0.12), (5.6, 2.2, 0.24), walk)
    G.build()
    F = Batch("yard_things")
    for s in (-1, 1):                                          # white fence along the sidewalk and the sides
        for k in range(17):
            F.box((s * (4.4 + k * 1.5), 36.6, 1.1), (0.7, 0.25, 2.2), white)
        for z in (0.7, 1.6):
            F.box((s * 16.4, 36.45, z), (25.0, 0.16, 0.3), white)
        for k in range(24):
            F.box((s * 29.0, 36.0 - k * 2.2, 1.1), (0.25, 0.7, 2.2), white)
        for z in (0.7, 1.6):
            F.box((s * 28.9, 10.0, z), (0.16, 52.0, 0.3), white)
    F.box((0, -4.5, 2.8), (7.0, 3.4, 0.4), wood)               # grandma's table inside
    for x in (-3.0, 3.0):
        for y in (-5.7, -3.3):
            F.box((x, y, 1.3), (0.5, 0.5, 2.6), wood)
    F.build()
    leaf, leaf2, trunk = mat("tree_leaf", "#3fa548", 0.8), mat("tree_leaf2", "#5cc24a", 0.8), mat("tree_trunk", "#7a4a2c", 0.9)
    T = Batch("yard_trees")
    for x, y, z in ((-23, -8, 1.5), (23.5, -10, 1.6), (-19, -26, 1.7), (17, -28, 1.8), (-38, 4, 1.4), (39, 2, 1.5), (0, -34, 1.7), (-46, 26, 1.4), (47, 28, 1.4)):
        K._round_tree(T, x, y, z, rng.choice((leaf, leaf2)), trunk, rng)
    for i in range(60):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(80, 200)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y < 34 or y > 62:
            K._round_tree(T, x, y, rng.uniform(1.6, 2.6), rng.choice((leaf, leaf2)), trunk, rng)
    for x, y in ((-12, 11), (-15, 12), (12, 11), (15.5, 12.5)):   # flower bushes
        T.cone((x, y, 0), 1.5, 1.0, 1.6, leaf2, sides=8)
    T.build()
    H = K.M["houses"]
    for i, (x, y, yaw) in enumerate(((-56, -6, 0), (58, -8, 0), (-98, -8, 0), (100, -6, 0), (-30, 82, 180), (22, 84, 180), (74, 82, 180), (-80, 82, 180))):
        K.place(H[i % 3], (x, y, 0), yaw=yaw, scale=1.0)
    K.place("mailbox", (5.2, 38.4, 0.18), yaw=0, occ=True)

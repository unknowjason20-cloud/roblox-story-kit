"""BREAKING: a cottage that bursts. One line in plan.json becomes all the flying parts (no Blender here, only paths).

    "props": [{"prop": "cottage", "pos": [0, 0, 0], "windows": "w2", "roof": "w5", "walls": "w5+0.35"}]

windows: the panes burst outwards. roof: it pops off, tumbles and lands behind the house. walls: all four fall outwards.
Leave a moment out and that part stays whole; a moment before the beat (-2) = already broken when it starts. People can stand inside (the house is 18 x 16 studs, the walls 13 high): somebody
who is 2.3 times as big fits exactly, with the face behind a front window at x = -4.8 or 4.8 and the outer arm at a side window.
"""
import math
import random

import propinfo

HX, HY, H = 9.0, 8.0, 13.0          # half width, half depth, height of the walls
STEP = 1 / 24.0
WINDOWS = [((-4.8, HY, 10.0), (0, 1), (5.0, 5.0)), ((4.8, HY, 10.0), (0, 1), (5.0, 5.0)),
           ((-HX, 0.0, 8.5), (-1, 0), (5.0, 5.0)), ((HX, 0.0, 8.5), (1, 0), (5.0, 5.0))]


def _part(prop, pos, path=None, yaw=0.0, vis=None, name=None, scale=1.0):
    d = dict(kind="lib", prop=prop, name=name or prop, said=False, pos=tuple(pos), yaw=yaw, scale=scale, size=propinfo.size(prop), soft=True)
    if path:
        d["path"] = path
    if vis:
        d["vis"] = vis
    return d


def _fly(rng, prop, start, vel, t0, t_end, g=52.0, scale=1.0):
    """A small piece: hidden, then thrown, then it lies on the ground."""
    x, y, z = start
    yaw, pitch, sy, sp = rng.uniform(0, 360), rng.uniform(0, 360), rng.uniform(-500, 500), rng.uniform(-700, 700)
    keys, t, down = [], 0.0, False
    while t0 + t < t_end + STEP and not down:
        zz = z + vel[2] * t - g * t * t / 2
        if zz <= 0.08:
            zz, down = 0.08, True
        keys.append((t0 + t, x + vel[0] * t, y + vel[1] * t, yaw + sy * t, zz, 0.0 if down else pitch + sp * t, scale))
        t += STEP
    return _part(prop, start, keys, vis=[[0.0, t0 <= 0], [t0, True]])


def cottage(p, at, dur):
    """-> the prop dicts for one cottage. at: turns "wN" into seconds of this beat."""
    rng = random.Random(p.get("seed", 4))
    ox, oy, oz = (list(p.get("pos", (0, 0, 0))) + [0])[:3]
    when = lambda k: at(p[k]) if p.get(k) is not None else None  # noqa: E731
    tg, tr, tw = when("windows"), when("roof"), when("walls")
    end = dur + 0.3
    out = []
    for prop, x, y, yaw in (("cottage_front", 0, HY, 0), ("cottage_back", 0, -HY, 180), ("cottage_side", HX, 0, -90), ("cottage_side", -HX, 0, 90)):
        path = None
        if tw is not None:                                     # hinged at the foot: slow start, hits the ground, one small bounce
            late = {"cottage_front": 0.0, "cottage_back": 0.12}.get(prop, 0.06)
            path, t = [(min(0.0, tw - STEP), ox + x, oy + y, yaw, oz, 0.0)], 0.0
            while tw + late + t < end + STEP:
                u = t / 0.62
                a = 88 * u ** 2.2 if u < 1 else 88 - 7 * max(0.0, math.sin(min(1.0, (u - 1) / 0.45) * math.pi))
                path.append((tw + late + t, ox + x, oy + y, yaw, oz + 0.15 * min(1, u), -a))
                t += STEP
        out.append(_part(prop, (ox + x, oy + y, oz), path, yaw=yaw))
    path = None
    if tr is not None:
        path, t = [(min(0.0, tr - STEP), ox, oy, 0.0, oz + H, 0.0)], 0.0
        while tr + t < end + STEP:                              # up, back and over
            z = H + 44 * t - 31 * t * t
            path.append((tr + t, ox - 9 * t, oy - 20 * t, -38 * t, oz + max(1.5, z), min(200.0, 105 * t)))
            t += STEP
    out.append(_part("cottage_roof", (ox, oy, oz + H), path))
    for (x, y, z), (nx, ny), (w, h) in WINDOWS:
        yaw = math.degrees(math.atan2(-nx, ny))
        pane = _part("window_pane", (ox + x, oy + y, oz + z - h / 2), yaw=yaw)
        gone = tg if tg is not None else tw
        if gone is not None:
            pane["vis"] = [[0.0, gone > 0], [gone, False]]
        out.append(pane)
        if tg is not None:
            for _ in range(p.get("shards", 9)):
                u, v, s = rng.uniform(-w / 2, w / 2), rng.uniform(-h / 2, h / 2), rng.uniform(9, 24)
                out.append(_fly(rng, "glass_shard", (ox + x + ny * u, oy + y - nx * u, oz + z + v),
                                (nx * s + rng.uniform(-6, 6), ny * s + rng.uniform(-6, 6), rng.uniform(2, 16)), tg, end, scale=rng.uniform(.7, 1.5)))
    if tr is not None:
        for i in range(p.get("planks", 22)):
            a = rng.uniform(0, 2 * math.pi)
            s = rng.uniform(10, 26)
            out.append(_fly(rng, rng.choice(("plank", "roof_tile", "roof_tile")), (ox + math.cos(a) * HX, oy + math.sin(a) * HY, oz + H),
                            (math.cos(a) * s, math.sin(a) * s, rng.uniform(14, 34)), tr + rng.uniform(0, .12), end, scale=rng.uniform(.8, 1.5)))
    return out, dict(windows=tg, roof=tr, walls=tw, base=(ox, oy, oz))

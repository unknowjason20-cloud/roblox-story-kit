"""RIDE: one camera that travels from picture to picture without a cut.

    ride(S, t0, stops)      stops = [dict(t=0.0, on=actor | [actors] | {"x","y","z"} | prop dict, size=.., az=.., ...), ...]
    whip_out(cam, t1, "right") / whip_in(cam, t0, "right")      hide a cut to another place in a fast turn

Why: the old videos cut every 0.7-0.9 s, always within the same place, and jumped closer after every cut. Here the camera
starts on A, pans or pulls back to B, runs along with somebody, circles them, and the next line is the next STOP of the
same shot. In plan.json: {"at": "w0", "ride": [{"at": "w0", "on": "ben", ...}, {"at": "w6", "on": "jax", ...}]}.

How: every stop is framed with shots.frame() on the posed bodies at that moment. Between two stops angle, distance and lens
run on a smooth curve through ALL stops (monotone cubic: never a kink, never an overshoot), while the aim keeps following
the people themselves, smoothed, so somebody who runs stays in the picture and a hop does not shake it.
Two stops with the same numbers = the camera rests there (and still creeps a little).
"""
import math

import shots as C

RATE = 60.0          # samples a second of a followed person
SOFT = 0.16          # s; how softly the aim follows (Gaussian, both directions: no lag)
STEP = 1 / 48.0      # s between camera keys
NAMES = ("dist", "az", "el", "fov", "sx", "sy", "roll")


def _pchip(xs, ys, x):
    """Monotone cubic through the points (Fritsch-Carlson); flat before the first and after the last."""
    n = len(xs)
    if n == 1 or x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n                                                      # starts and lands softly
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = next(k for k in range(n - 1) if x <= xs[k + 1])
    u = (x - xs[i]) / h[i]
    return ((1 + 2 * u) * (1 - u) ** 2 * ys[i] + u * (1 - u) ** 2 * h[i] * m[i]
            + u * u * (3 - 2 * u) * ys[i + 1] + u * u * (u - 1) * h[i] * m[i + 1])


class _Track:
    """Smoothed path of what a stop looks at, from t0 to t1."""

    def __init__(self, subject, t0, t1, point_at=None):
        self.t0 = t0
        subs = subject if isinstance(subject, (list, tuple)) else [subject]
        if not any(C._is_actor(s) for s in subs) and point_at is None:
            self.still = C.points(subs[0], t0)[1] if len(subs) == 1 else None
            if self.still is None:
                ps = [C.points(s, t0)[1] for s in subs]
                self.still = tuple(sum(p[k] for p in ps) / len(ps) for k in range(3))
            return
        self.still = None
        n = int((t1 - t0) * RATE) + 2
        raw = []
        for i in range(n):
            t = t0 + i / RATE
            ps = [point_at(t)] if point_at else [s.bounds(t)["head"] if C._is_actor(s) else C.points(s, t)[1] for s in subs]
            raw.append(tuple(sum(p[k] for p in ps) / len(ps) for k in range(3)))
        w = int(3 * SOFT * RATE)
        ker = [math.exp(-0.5 * (j / (SOFT * RATE)) ** 2) for j in range(-w, w + 1)]

        def pt(i):                                                    # past the ends: keep moving in the same direction
            if 0 <= i < n:
                return raw[i]
            e, q = (0, min(n - 1, 4)) if i < 0 else (n - 1, max(0, n - 5))
            s = (i - e) / max(1, abs(q - e))
            return tuple(raw[e][k] + (raw[e][k] - raw[q][k]) * abs(s) for k in range(3))
        tot = sum(ker)
        self.p = [tuple(sum(ker[j + w] * pt(i + j)[k] for j in range(-w, w + 1)) / tot for k in range(3)) for i in range(n)]

    def at(self, t):
        if self.still:
            return self.still
        f = max(0.0, min(len(self.p) - 1.001, (t - self.t0) * RATE))
        i = int(f)
        u = f - i
        return tuple(self.p[i][k] * (1 - u) + self.p[i + 1][k] * u for k in range(3))


def ride(S, t0, stops, t_end=None, creep=0.018, handheld=0.0):
    """Hard cut at t0 to a camera that then travels through all stops. Returns the camera.
    stop: t, on, and any of size, height, az, world_az, fov, side, el, face_y, width, top_y, roll (as in shots.frame),
    point_at (function t -> x, y, z, for a moving prop). creep: share a second it keeps coming closer (0 = off)."""
    C.prepare(S)
    stops = sorted(stops, key=lambda s: s["t"])
    t_end = S.duration if t_end is None else t_end
    if stops[0]["t"] > t0 + 1e-6:
        stops[0] = dict(stops[0], t=t0)
    vs, tracks = [], []
    for s in stops:
        kw = {k: s[k] for k in ("size", "height", "az", "world_az", "fov", "side", "el", "face_y", "width", "top_y") if s.get(k) is not None}
        v = C.frame(S, s["on"], min(max(s["t"], 0.0), S.duration), **kw)
        v["roll"] = s.get("roll", 0.0)
        if vs:                                                        # the short way round
            v["az"] = vs[-1]["az"] + ((v["az"] - vs[-1]["az"] + 180) % 360 - 180) + 360 * s.get("turns", 0)
        tr = next((q for o, q, f in tracks if o is s["on"] and f is s.get("point_at")), None) \
            or _Track(s["on"], t0, t_end + 0.1, s.get("point_at"))
        tracks.append((s["on"], tr, s.get("point_at")))
        p = tr.at(s["t"])
        v["off"] = tuple(v["t" + ax] - p[k] for k, ax in enumerate("xyz"))
        vs.append(v)
    ts = [s["t"] for s in stops]
    cols = {n: [math.log(v["dist"]) if n == "dist" else v[n] for v in vs] for n in NAMES}
    offs = [[v["off"][k] for v in vs] for k in range(3)]

    def sample(t):
        out = {n: _pchip(ts, cols[n], t) for n in NAMES}
        out["dist"] = math.exp(out["dist"]) * (1 - creep * (t - t0))
        i = max(0, min(len(ts) - 2, sum(1 for q in ts[1:] if q <= t))) if len(ts) > 1 else 0
        if len(ts) == 1 or tracks[i][1] is tracks[min(i + 1, len(ts) - 1)][1]:
            p = tracks[i][1].at(t)
        else:
            u = max(0.0, min(1.0, (t - ts[i]) / (ts[i + 1] - ts[i])))
            u = u * u * (3 - 2 * u)
            a, b = tracks[i][1].at(t), tracks[i + 1][1].at(t)
            p = tuple(a[k] * (1 - u) + b[k] * u for k in range(3))
        for k, ax in enumerate("xyz"):
            out["t" + ax] = p[k] + _pchip(ts, offs[k], t)
        return out

    first = {k: v for k, v in sample(t0).items()}
    subs = []
    for s in stops:
        for q in (s["on"] if isinstance(s["on"], (list, tuple)) else [s["on"]]):
            if C._is_actor(q) and q not in subs:
                subs.append(q)
    cam = C._cut(S, t0, first, subs, "ride", "hold", 0.0, 0.0)
    cam.info["ride"] = [(s["t"], [q for q in (s["on"] if isinstance(s["on"], (list, tuple)) else [s["on"]]) if C._is_actor(q)]) for s in stops]
    n = int(math.ceil((t_end - t0) / STEP)) + 1
    lin = lambda u: u  # noqa: E731
    keys = {c: [] for c in cam.NAMES}
    for i in range(n + 1):
        t = t0 + i * STEP
        for c, v in sample(min(t, t_end + 0.08)).items():
            keys[c].append((t, float(v), lin))
    for c, ks in keys.items():
        if ks:
            cam.ch[c].keys = ks
    if handheld:
        C.handheld(cam, t0, roll=handheld)
    return cam


def over(S, t0, subject, front, side="right", size=0.55, amount=0.05, drift=0.2):
    """Past `front`'s shoulder (their right or left) at `subject`'s face: the subject stands clear on one side of the
    picture, the shoulder and head of `front` fill the other edge."""
    C.prepare(S)
    b, f = subject.bounds(t0 + 0.1), front.bounds(t0 + 0.1)
    h, o = b["head"], f["head"]
    dx, dy = h[0] - o[0], h[1] - o[1]
    n = math.hypot(dx, dy) or 1e-6
    dx, dy = dx / n, dy / n
    s = 1.0 if side == "right" else -1.0                              # (dy, -dx) = to the right when looking along d
    k = max(0.6, (o[2] - 0.0) / 4.5)                                  # a little person has a little shoulder
    pos = (o[0] - dx * 3.6 * k + dy * s * 2.5 * k, o[1] - dy * 3.6 * k - dx * s * 2.5 * k, o[2] + 0.5 * k)
    rel = (h[0] - pos[0], h[1] - pos[1])
    dist = math.hypot(*rel)
    tall = b["top"] - max(0.0, b["min"][2])
    half = tall / (2 * size)                                          # studs from the middle to the top of the picture
    fov = max(16.0, min(60.0, math.degrees(2 * math.atan(half / dist))))
    off = 0.17 * 2 * dist * math.tan(math.radians(fov) / 2) * 9 / 16  # subject goes to the side away from the shoulder
    px, py = rel[1] / dist, -rel[0] / dist                            # right of the picture
    tx, ty = h[0] - px * s * off, h[1] - py * s * off
    tz = h[2] - 0.10 * tall / size
    d = (pos[0] - tx, pos[1] - ty, pos[2] - tz)
    v = dict(tx=tx, ty=ty, tz=tz, dist=math.sqrt(sum(c * c for c in d)), fov=fov, roll=0.0, sx=0.0, sy=0.0,
             az=math.degrees(math.atan2(-d[0], d[1])), el=math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))))
    return C._cut(S, t0, v, [subject], "over", "push", amount, drift)


SIDE = {"right": -1.0, "left": 1.0}


def whip_out(cam, t1, direction="right", dur=0.17, deg=75.0):
    """The shot ends in a fast turn to `direction` (the last `dur` seconds before t1)."""
    s = SIDE[direction]
    C.rig(cam).off(lambda t: dict(pan=s * deg * max(0.0, min(1.0, (t - t1 + dur) / dur)) ** 2.4))
    cam.info["whip_out"] = direction
    return cam


def whip_in(cam, t0, direction="right", dur=0.24, deg=75.0):
    """The next shot starts in the same turn and lands. Same direction as the whip_out before it."""
    s = SIDE[direction]
    C.rig(cam).off(lambda t: dict(pan=-s * deg * (1 - max(0.0, min(1.0, (t - t0) / dur))) ** 2.6))
    cam.info["whip_in"] = direction
    cam.info["lands"] = dur
    return cam

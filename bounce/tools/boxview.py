"""BOXVIEW: look at acting and camera in seconds, without Blender. Bodies, props and the ground as simple blocks.

    python bounce/tools/boxview.py <clip folder> <beat> [<beat> ...] [--fps 8] [--cols 12] [--mp4] [--out file.png]
      -> one sheet of small pictures per beat (what the real camera sees), or with --mp4 a small moving film at 24 fps

It shows: is he doing something, where is he in the picture, does the camera flow, does a hand reach the thing. It does not
show houses, light, faces (the face name is written above the picture) or whether a house stands in the way.
"""
import argparse
import contextlib
import io
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_story as PS  # noqa: E402
import anim  # noqa: E402
import shots as C  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

FACES = ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))   # corner indices (x, y, z bits)
SKIN, LEGS = (236, 196, 150), (52, 58, 84)
SHIRT = [(46, 110, 220), (214, 74, 62), (60, 160, 90), (230, 160, 40), (150, 90, 190), (90, 170, 190), (200, 110, 150)]


def _box(c, h):
    return [(c[0] + sx * h[0], c[1] + sy * h[1], c[2] + sz * h[2]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


def body(a, t, col):
    """[(corners in the world, colour)] of the six blocks, plus a nose so the front can be told from the back."""
    w = a.world(t)
    e, s, yw = w["eul"], w["scale"], w["yaw"]
    T = anim.euler_matrix(e["Torso"])
    c, q = math.cos(yw), math.sin(yw)

    def out(p):
        x, y, z = p[0] * s, p[1] * s, (p[2] + anim.TORSO_H) * s
        return (w["loc"][0] + x * c - y * q, w["loc"][1] + x * q + y * c, w["loc"][2] + z)
    parts = [([out(anim.mat_vec(T, v)) for v in _box((0, 0, 0), (1, .5, 1))], col)]
    for n, (piv, half, cen) in anim.PARTS.items():
        M, pw = anim.mat_mul(T, anim.joint_matrix(n, e[n])), anim.mat_vec(T, piv)
        put = lambda v: out(tuple(anim.mat_vec(M, v)[i] + pw[i] for i in range(3)))  # noqa: E731
        parts.append(([put(v) for v in _box(cen, half)], SKIN if n == "Head" else LEGS if "Leg" in n else tuple(int(v * .8) for v in col)))
        if n == "Head":
            parts.append(([put(v) for v in _box((0, .66, .5), (.13, .1, .13))], (150, 60, 40)))
        if n == "Right Arm" and any(t0 <= t < t1 for _, t0, t1 in getattr(a, "held", [])):
            parts.append(([put(v) for v in _box((.5, .3, -1.7), (.42, .42, .42))], (255, 225, 60)))
    return parts


def picture(S, t, W=180, note=""):
    H = W * 16 // 9
    cam = S.camera_at(t).sample(t)
    im = Image.new("RGB", (W, H), (150, 200, 240))
    d = ImageDraw.Draw(im)
    f, r, up = C._basis(cam["pos"], cam["target"], cam["roll"])
    k = 1 / (2 * math.tan(math.radians(cam["fov"]) / 2))

    def view(p):
        q = tuple(p[i] - cam["pos"][i] for i in range(3))
        return C._dot(q, r), C._dot(q, up), C._dot(q, f)

    def pix(v):
        z = max(.05, v[2])
        return ((.5 + (v[0] * k / z - cam["sx"]) / C.ASPECT) * W, (.5 - (v[1] * k / z - cam["sy"])) * H)
    polys = []
    gx, gy = round(cam["target"][0] / 6) * 6, round(cam["target"][1] / 6) * 6
    for i in range(-14, 14):                                          # ground: a chess board of 6 studs
        for j in range(-14, 14):
            x, y = gx + i * 6, gy + j * 6
            q = [view(p) for p in ((x, y, 0), (x + 6, y, 0), (x + 6, y + 6, 0), (x, y + 6, 0))]
            if min(v[2] for v in q) > .3:
                road = abs(y + 3) < 12 and S.set.startswith("town")
                a, b = ((108, 110, 122), (122, 124, 136)) if road else ((120, 180, 110), (134, 194, 122))
                polys.append((1e6 + sum(v[2] for v in q), [pix(v) for v in q], a if (x // 6 + y // 6) % 2 else b))
    boxes = []
    for n, a in enumerate(S.actors):
        if a.visible_at(t) and not a.name.startswith("_spot"):
            boxes += body(a, t, SHIRT[n % len(SHIRT)])
    for p in S.props:
        if p.get("kind") in ("box", "lib") and "size" in p:
            vis = True
            for tv, on in p.get("vis") or []:
                vis = on if t >= tv else vis
            if vis:
                x, y, z = PS._prop_mid(p, t) if p.get("path") else (p["pos"][0], p["pos"][1], p["pos"][2] + p["size"][2] / 2)
                boxes.append((_box((x, y, z), [v / 2 for v in p["size"]]), (196, 150, 96)))
    for pts, col in boxes:
        v = [view(p) for p in pts]
        if min(q[2] for q in v) < .3:
            continue
        mid = [sum(p[i] for p in pts) / 8 for i in range(3)]
        for fi, idx in enumerate(FACES):
            fc = [sum(pts[i][q] for i in idx) / 4 for q in range(3)]
            n_ = tuple(fc[i] - mid[i] for i in range(3))
            if C._dot(n_, tuple(cam["pos"][i] - fc[i] for i in range(3))) <= 0:
                continue
            nn = C._norm(n_)
            sh = .72 + .28 * max(0, nn[2]) + .12 * nn[1]
            polys.append((sum(v[i][2] for i in idx), [pix(v[i]) for i in idx], tuple(min(255, int(c * sh)) for c in col)))
    for _, q, col in sorted(polys, key=lambda p: -p[0]):
        d.polygon(q, fill=col)
    d.text((3, 2), note, fill=(0, 0, 0))
    return im


def build(clip, i):
    plan = PS.Plan(clip)
    with contextlib.redirect_stdout(io.StringIO()):
        S = PS.build_beat(plan, i)
        S.prepare()
    return S


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("beats", nargs="+", type=int)
    ap.add_argument("--fps", type=float, default=8)
    ap.add_argument("--cols", type=int, default=12)
    ap.add_argument("--width", type=int, default=150)
    ap.add_argument("--mp4", action="store_true")
    ap.add_argument("--out")
    o = ap.parse_args()
    out = o.out or os.path.join(o.clip, "boxview." + ("mp4" if o.mp4 else "png"))
    fps, W = (24, 360) if o.mp4 else (o.fps, o.width)
    ims = []
    for i in o.beats:
        S = build(o.clip, i)
        for n in range(int(S.duration * fps)):
            t = n / fps
            faces = " ".join(filter(None, {a.face_at(t) for a in S.actors if a.visible_at(t) and not getattr(a, "extra", False)}))
            cut = sum(1 for q, _ in S.cuts if q <= t + 1e-6)
            ims.append(picture(S, t, W, "%d %.1f #%d %s" % (i, t, cut, faces)))
    if o.mp4:
        w, h = ims[0].size
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (w, h), "-r", "24", "-i", "-",
                              "-threads", "2", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for im in ims:
            p.stdin.write(im.tobytes())
        p.stdin.close()
        p.wait()
    else:
        w, h = ims[0].size
        rows = math.ceil(len(ims) / o.cols)
        sheet = Image.new("RGB", (w * min(o.cols, len(ims)), h * rows))
        for n, im in enumerate(ims):
            sheet.paste(im, (n % o.cols * w, n // o.cols * h))
        sheet.save(out)
    print(out, len(ims), "pictures")


if __name__ == "__main__":
    main()

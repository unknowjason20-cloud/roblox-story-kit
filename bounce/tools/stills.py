"""Quick look: a few small pictures per beat instead of the whole video.

    python bounce/tools/stills.py <clip_dir> <out.jpg> [--beats 0,3,7] [--per 2] [--res 270x480]

Draws `--per` moments of every shot (just after the cut and near its end) and puts them on one sheet, one row per beat.
"""
import argparse
import importlib.util
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
sys.path[:0] = [B, os.path.join(B, "core")]
import run  # noqa: E402
import anim  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("out")
ap.add_argument("--beats", default=None)
ap.add_argument("--per", type=int, default=2)
ap.add_argument("--res", default="270x480")
ap.add_argument("--frames", default=None, help="exact frames (1-based) of the one beat given")
a = ap.parse_args()
GPU = run._settings().load().get("gpu_backend")          # the same graphics as the real video (Vulkan crashes on small PCs)
GPU = ["--gpu-backend", GPU] if GPU else []
clip = os.path.abspath(a.clip)
spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)
beats = [int(v) for v in a.beats.split(",")] if a.beats else range(len(story.SEGMENTS))
rows = []
for i in beats:
    S = story.build(i)
    data = S.bake(story.FPS)
    n = len(data["frames"])
    cuts = [k for k in range(n) if k == 0 or data["frames"][k].get("cut") != data["frames"][k - 1].get("cut")] + [n]
    want = []
    for c0, c1 in zip(cuts, cuts[1:]):
        want += [c0 + max(0, min(c1 - c0 - 1, round((c1 - c0 - 1) * u))) + 1
                 for u in ([0.5] if a.per == 1 else [0.12 + 0.8 * k / (a.per - 1) for k in range(a.per)])]
    want = [int(v) for v in a.frames.split(",")] if a.frames else sorted(set(want))
    d = os.path.join(clip, "stills", "%02d" % i)
    os.makedirs(d, exist_ok=True)
    anim.save(data, os.path.join(d, "bake.json"))
    r = subprocess.run([run.blender_exe(), "-b", *GPU, "--python", os.path.join(B, "render", "blender_render.py"), "--",
                        os.path.join(d, "bake.json"), d, "--res", a.res, "--samples", "6", "--blur", "0",
                        "--stills", ",".join(map(str, want))], capture_output=True, text=True, errors="replace")
    if "RENDERED" not in r.stdout:
        print("beat", i, "FAILED", r.stdout[-1200:], r.stderr[-2500:])
        continue
    if "Traceback" in r.stderr + r.stdout:
        print("beat", i, "warning", (r.stdout + r.stderr)[-1500:])
    rows.append((i, [(f, os.path.join(d, "%04d.png" % f)) for f in want]))
if rows:
    w, h = [int(v) for v in a.res.split("x")]
    sheet = Image.new("RGB", (w * max(len(r[1]) for r in rows), h * len(rows)), "#222222")
    for y, (i, ims) in enumerate(rows):
        for x, (f, p) in enumerate(ims):
            im = Image.open(p).convert("RGB")
            ImageDraw.Draw(im).text((5, 4), "b%d f%d" % (i, f), fill="yellow", stroke_width=2, stroke_fill="black")
            sheet.paste(im, (x * w, y * h))
    sheet.save(a.out, quality=88)
    print("sheet ->", a.out, sheet.size)

"""MOTION REPORT: is the hero really doing things, and does the camera flow?

    python bounce/tools/motion_report.py <clip folder>        also printed by  make_video.py check  for "style": 2

Counted from the built scenes, no rendering. The goals come from 146 shots of 10 successful story Shorts against
videos where the hero mostly stood still. They are goals for how it feels, not a promise of views.
"""
import contextlib
import io
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_story as PS  # noqa: E402  (sets the paths for the rest)
import shot_check  # noqa: E402

FPS = 24
LIMB, YAW, RUN = 40.0, 40.0, 1.5      # deg/s, deg/s, studs/s: slower than this is only swaying
PAUSE = 0.6                            # s; a held gesture this short still belongs to the action


class Report:
    def __init__(self, hero):
        self.hero, self.acts, self.shots, self.dur, self.front = hero, [], [], 0.0, []

    def add(self, S, t0):
        """Count one built beat that starts at t0."""
        n = int(round(S.duration * FPS))
        self.dur += S.duration
        a = next((x for x in S.actors if x.avatar == self.hero and not getattr(x, "extra", False)), None)
        if a:
            a.only_acting = True                       # swaying and glancing don't count as doing something
            w = [a.world(f / FPS) for f in range(n + 1)]
            a.only_acting = False
            for f in range(n):
                p, q = w[f], w[f + 1]
                v = math.dist(p["loc"], q["loc"]) * FPS
                limb = max(abs(math.degrees(x - y)) for k in p["eul"] if k != "Head" for x, y in zip(p["eul"][k], q["eul"][k])) * FPS
                yaw = abs(math.degrees(p["yaw"] - q["yaw"])) * FPS
                if shot_check.on_screen(S, a, f / FPS):
                    self.acts.append((t0 + f / FPS, v > RUN or limb > LIMB or yaw > YAW))
        cuts = sorted(S.cuts, key=lambda c: c[0])
        for k, (c0, cam) in enumerate(cuts):
            c1 = cuts[k + 1][0] if k + 1 < len(cuts) else S.duration
            if c1 - c0 < 0.05:
                continue
            p, q = cam.sample(c0 + 0.01), cam.sample(c1 - 0.02)
            size = lambda s: math.dist(s["pos"], s["target"]) * math.tan(math.radians(s["fov"]) / 2)  # noqa: E731
            pan = lambda s: math.degrees(math.atan2(s["target"][0] - s["pos"][0], s["target"][1] - s["pos"][1]))  # noqa: E731
            turn = abs((pan(q) - pan(p) + 180) % 360 - 180)
            z = size(p) / max(1e-6, size(q))
            go = math.dist(p["pos"], q["pos"])
            info = getattr(cam, "info", None) or {}
            kind = "flow" if info.get("ride") or turn > 12 or (info.get("follow") and go > 4) else "out" if z < 0.96 else "in" if z > 1.04 else "still"
            self.shots.append((t0 + c0, c1 - c0, kind))
            sub = next((x for x in info.get("subjects", []) if x.visible_at(c0 + 0.05)), None)
            if sub and not info.get("swoop"):
                t = (c0 + c1) / 2
                h, s = sub.bounds(t)["head"], cam.sample(t)["pos"]
                y = sub.world(t)["yaw"]
                d = math.hypot(s[0] - h[0], s[1] - h[1]) or 1e-6
                c = (-math.sin(y) * (s[0] - h[0]) + math.cos(y) * (s[1] - h[1])) / d
                self.front.append(math.degrees(math.acos(max(-1, min(1, c)))) < 40)

    def numbers(self):
        """idle: share of the hero's time on screen without an action; gap: (longest such stretch, when)."""
        idle, run, gap, prev = 0, [], (0.0, 0.0), None
        for t, act in self.acts + [(1e9, True)]:
            if act or (prev is not None and t - prev > 0.5):
                if run and len(run) / FPS > PAUSE:
                    idle += len(run)
                    gap = max(gap, (len(run) / FPS, run[0]))
                run = []
            if not act:
                run.append(t)
            prev = t
        n, d = max(1, len(self.shots)), max(1e-6, self.dur)
        share = lambda k: sum(1 for s in self.shots if s[2] == k) / n  # noqa: E731
        return dict(idle=idle / max(1, len(self.acts)), gap=gap, per10=len(self.shots) / d * 10, mean=d / n,
                    long=sum(s[1] for s in self.shots if s[1] > 2.0) / d, n_long=sum(1 for s in self.shots if s[1] > 2.0),
                    push=share("in"), out=share("out"), flow=share("flow"), still=share("still"), front=sum(self.front) / max(1, len(self.front)))

    def lines(self):
        r = self.numbers()
        p = lambda v: "%d%%" % round(100 * v)  # noqa: E731
        rows = [("hero on screen but doing nothing", p(r["idle"]), "15% or less", r["idle"] <= 0.18),
                ("longest time without a real action", "%.1f s (at %.1f s)" % r["gap"], "under 2 s", r["gap"][0] <= 2.0),
                ("cuts in 10 seconds", "%.1f" % r["per10"], "5 to 9", 4.5 <= r["per10"] <= 9.5),
                ("time inside shots longer than 2 s", "%s in %d shot(s)" % (p(r["long"]), r["n_long"]), "20% or more", r["long"] >= 0.2),
                ("shots that only push closer", p(r["push"]), "60% or less", r["push"] <= 0.6),
                ("shots that travel, turn or follow", p(r["flow"]), "20% or more", r["flow"] >= 0.2),
                ("shots that pull back", p(r["out"]), "10% or more", r["out"] >= 0.1),
                ("seen straight from the front", p(r["front"]), "65% or less", r["front"] <= 0.65)]
        return ["  %s %-36s %-20s goal: %s" % ("ok  " if ok else "LOOK", a, b, g) for a, b, g, ok in rows]


def main():
    clip = sys.argv[1]
    plan = PS.Plan(clip)
    r = Report(sys.argv[2] if len(sys.argv) > 2 else plan.p.get("main_character") or "jax")
    for i, b in enumerate(plan.p["beats"]):
        with contextlib.redirect_stdout(io.StringIO()):
            S = PS.build_beat(plan, i)
            S.prepare()
        r.add(S, b["_t0"])
    print("\n".join(r.lines()))


if __name__ == "__main__":
    main()
